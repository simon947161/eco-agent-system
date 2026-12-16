// Synthetic S1, one square metre, one hour. No observations.
const input = {site:"S1", t0:"2000-01-01T00:00Z", seconds:3600,
  air:300, largeScale:296, surface:302, conductance:10, capacity:200000,
  netRadiation:200, water:20, rain:1, runoff:0.2, evaporation:0.1,
  latentHeat:2450000, solute:40, concentration:2};
function step(x, weight) {
  const air=x.air+weight*(x.largeScale-x.air);
  const H=x.conductance*(x.surface-air);
  const energy=(x.netRadiation-H)*x.seconds-x.evaporation*x.latentHeat;
  const surface=x.surface+energy/x.capacity;
  const water=x.water+x.rain-x.runoff-x.evaporation;
  const solute=x.solute-x.runoff*x.concentration;
  const residual=[water-x.water-x.rain+x.runoff+x.evaporation,
    (surface-x.surface)*x.capacity+H*x.seconds+x.evaporation*x.latentHeat-x.netRadiation*x.seconds,
    solute-x.solute+x.runoff*x.concentration];
  if(!residual.every((v,i)=>Math.abs(v)<[1e-10,1e-6,1e-10][i])||water<0||solute<0) throw Error("closure");
  return {weight,air,H,surface,water,solute,residual,skill:"INCONCLUSIVE"};
}
const pair=[0,0.5].map(w=>step(input,w));
if(Math.abs(pair[1].surface-pair[0].surface+0.36)>1e-10) throw Error("contrast");
console.log(JSON.stringify({input,pair},null,2));
