"""One pinned CPU artifact only. Launch via python -I -B."""
import hashlib
import io
import json
import os
from pathlib import Path
import sys

WEIGHT = '4f0f53717f1c62426fe98faa0459d33bc8f9862a87e8484ca3869ca899e7841d'
SOURCE = 'bda2c4cb713938bc2e2a9c32fbd66fc32c40b9138eca782b9a9b7e12398e4f25'


def require(condition):
    if not condition:
        raise ValueError('outside pinned contract')


def deny(event, args):
    if event.startswith(('socket.connect', 'socket.getaddrinfo', 'socket.sendto',
                         'socket.bind', 'subprocess.', 'os.system', 'os.spawn')):
        raise PermissionError(event)


def isolate():
    require(sys.flags.isolated and sys.dont_write_bytecode)
    sys.addaudithook(deny)
    for key in list(os.environ):
        if key.upper() not in {'SYSTEMROOT','WINDIR','TEMP','TMP','NUMBER_OF_PROCESSORS',
                               'PROCESSOR_ARCHITECTURE','SYSTEMDRIVE'}:
            del os.environ[key]
    os.environ.update(TORCH_FORCE_WEIGHTS_ONLY_LOAD='1', HF_HUB_OFFLINE='1',
                      HF_HUB_DISABLE_TELEMETRY='1', CUDA_VISIBLE_DEVICES='',
                      OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
                      HF_HOME=str(Path.cwd()/'cache'), USERPROFILE=str(Path.cwd()))


def restricted(path):
    import torch
    require(torch.__version__.split('+')[0]=='2.16.0')
    torch.set_num_threads(1)
    torch.serialization.clear_safe_globals()
    require(not torch.serialization.get_safe_globals())
    require(path.stat().st_size == 75419490)
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest()==WEIGHT)
    return torch.load(io.BytesIO(data), map_location='cpu', weights_only=True)


def primitive(v):
    if type(v) is dict:
        return all(type(k) is str and k.isidentifier() and not k.startswith('_')
                   and primitive(x) for k,x in v.items())
    if type(v) is list:
        return all(primitive(x) for x in v)
    return type(v) in (int,float,str,bool,type(None))


def digest(config):
    require(primitive(config))
    return hashlib.sha256(json.dumps(config,sort_keys=True,allow_nan=False).encode()).hexdigest()


CONFIG = 'ce66526c37e287e8096caf131cf0158833e9c1865790c0302495048038ddb5e0'


def validate(d):
    import torch
    require(type(d) is dict and set(d)=={'model_state_dict','model_config'})
    require(digest(d['model_config'])==CONFIG)
    state = d['model_state_dict']
    require(type(state) is dict and len(state)==148)
    for k,v in state.items():
        require(type(k) is str and k.startswith('model.') and k.count('model.')==1)
        require(type(v) is torch.Tensor and v.dtype==torch.float32 and
                v.device.type=='cpu' and v.is_contiguous() and torch.isfinite(v).all().item())


def fingerprint(model):
    h = hashlib.sha256()
    for name,v in sorted(model.state_dict().items()):
        h.update(name.encode())
        h.update(v.detach().numpy().tobytes())
    return h.hexdigest()


def prepare(src, path):
    files = sorted(src.rglob('*.py'),key=lambda p:p.as_posix())
    require(hashlib.sha256(b''.join(p.read_bytes() for p in files)).hexdigest()==SOURCE)
    require(not list(src.rglob('*.pyc')) and not list(src.rglob('*.pyd')))
    d = restricted(path)
    validate(d)
    for bad in ({**d['model_config'],'unsupported':True}, {'bad':object()}):
        try:
            validate(dict(d,model_config=bad))
        except ValueError:
            continue
        raise RuntimeError('invalid config accepted')
    sys.path.append(str(src.resolve()))
    import torch
    import numpy as np
    from causalpfn import CATEEstimator
    from causalpfn.models.icl_model import InContextModel
    from sklearn.decomposition import TruncatedSVD

    cfg, state = d['model_config'], d['model_state_dict']
    net = InContextModel.load(state, cfg).eval().requires_grad_(False)
    loaded = net.model.state_dict()
    require(set(state)=={'model.'+k for k in loaded})
    for k,v in loaded.items():
        saved = state['model.'+k]
        require(v.dtype==saved.dtype and torch.equal(v,saved))
    initial = fingerprint(net)

    class Offline(CATEEstimator):
        def load_model(self):
            self.icl_model = net
            self.max_feature_size = cfg['model']['max_num_features']-1
            self.x_dim_transformer = TruncatedSVD(n_components=self.max_feature_size,algorithm='arpack')

    def predict(train, query):
        estimator = Offline(device=torch.device('cpu'),calibrate=False,cache_dir='.')
        x,t,y = zip(*train)
        estimator.fit(np.asarray(x,float),np.asarray(t,float),np.asarray(y,float))
        q = np.asarray(query,float)
        pred = estimator.estimate_cate(q)
        bounds = estimator.estimate_cate_CI(q,alpha=.05,n_samples=512)
        width = bounds['upper_bound']-bounds['lower_bound']
        require(fingerprint(net)==initial and np.isfinite(pred).all())
        require(np.isfinite(width).all() and (width>=0).all())
        return pred.tolist(),float(np.mean(width))
    return predict, initial


if __name__=='__main__':
    isolate()
    predict, before = prepare(Path(sys.argv[1]),Path(sys.argv[2]))
    import torch
    torch.manual_seed(271)
    print('restricted state OK, negative configs rejected, SHA256 before',before)
    data = [((i%5,i%3),i%2,i%5+2*(i%2)) for i in range(64)]
    print('smoke CATE and mean interval width',predict(data,[(1,1),(2,0)]))
    print('state unchanged',before)
