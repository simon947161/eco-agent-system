def simulate(x, z, w, a):
    """Flux totals in mm over one day. Return storage, residual and fluxes."""
    initial, cap = 50+20*x, 90+10*w
    rain, demand, irrigation = 8+6*z, 4-z, 12*a
    available = initial+rain+irrigation
    runoff = max(0, available-cap)
    wet = available-runoff
    et = min(wet, demand*wet/cap)
    drainage = .5*max(0, wet-et-.75*cap)
    end = wet-et-drainage
    residual = end-initial-rain-irrigation+et+runoff+drainage
    return end, residual, et, runoff, drainage

