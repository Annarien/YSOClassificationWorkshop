import numpy as np
from matplotlib import pyplot as plt
# Shared function in plots.py that draws the Galactic quadrant lines on the longitude plots
from plots import add_quadrant_lines
# The text sizes from plots.py, so these plots use the same (bigger) text as the others
from plots import AXIS_LABEL_FONTSIZE, TICK_LABEL_FONTSIZE, LEGEND_FONTSIZE

def fractions_of_classes(allsources_class1, allsources_class2, allsources_transition_disk, allssources_distance, allsources_longitude, allsources_names):

    frac_class2_class1 = []
    td_frac = []
    error_class2_class1 = []
    error_td_frac = []
    longitude = []


    for i in range(0,len(allsources_names)):
        num_class1 = allsources_class1[i]
        num_class2 = allsources_class2[i]
        num_td = allsources_transition_disk[i]
        # Longitudes on 0-360 degrees, e.g. -10 -> 350
        longitude.append(allsources_longitude[i] % 360)

        if num_class1 == 0:
            # NaN (not skipped), so every ratio stays matched to its region name and longitude
            frac_class2_class1.append(np.nan)
            error_class2_class1.append(np.nan)
        else:
            frac_class2_class1.append(num_class2/num_class1)
            error_class2_class1.append(np.sqrt(num_class2)/num_class1)  # crude, better to use bootstrap

        if num_td == 0:
            td_frac.append(0)  # Append 0, don't skip
            error_td_frac.append(0)  # Append 0, don't skip
        else:
            td_frac.append(num_td/(num_class2+num_td))
            error_td_frac.append(np.sqrt(num_td)/(num_class2+num_td))  # crude, better to use bootstrap

    # Plot 1
    # Changed: figure size from (6,5) to (8,7), so the bigger axis text fits
    plt.figure(figsize=(8,7))
    plt.errorbar(frac_class2_class1, td_frac, xerr=error_class2_class1, yerr=error_td_frac,
                 fmt='o', capsize=3, color='tab:blue', markersize=8)

    # Added: linear trendline with a ±1σ band, like the other plots in the Metrics folder
    plot_trendline(frac_class2_class1, td_frac, deg=1)

    plt.xscale('linear')
    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel(r'Evolutionary ratio $N_{\rm II}/N_{\rm I}$', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel(r'Transition disk fraction $N_{\rm TD}/(N_{\rm II}+N_{\rm TD})$', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.ylim(0, 0.6)
    # Added: legend so the trendline equation is shown
    plt.legend(fontsize=LEGEND_FONTSIZE)
    plt.tight_layout()
    plt.savefig('Metrics/EvolutionOfTransitionDisks.png')
    plt.show()
    plt.close()

    #Plot 2
    plt.figure(figsize=(14,6))
    plt.scatter(longitude, frac_class2_class1, color='tab:blue',s=20, marker = 'o')

    # Second-degree trendline
    plot_trendline(longitude, frac_class2_class1, deg=2)

    # Added: lines marking the four Galactic quadrants (at 90, 180 and 270 degrees)
    add_quadrant_lines()

    plt.xscale('linear')
    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel('Galactic Longitude (l) (deg)', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel(r'Evolutionary ratio $N_{\rm II}/N_{\rm I}$', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xlim(0, 360)
    plt.xticks(np.arange(0, 361, 20), fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.legend(fontsize=LEGEND_FONTSIZE)
    plt.tight_layout()
    plt.savefig('Metrics/RatioOfClasses.png')
    plt.show()
    plt.close()

    #plot 3
    plt.figure(figsize=(14,6))
    plt.scatter(longitude, td_frac,color='tab:blue',s=20, marker = 'o' )

    # Second-degree trendline
    plot_trendline(longitude, td_frac, deg=2)

    # Added: lines marking the four Galactic quadrants (at 90, 180 and 270 degrees)
    add_quadrant_lines()

    plt.xscale('linear')
    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel('Galactic Longitude (l) (deg)', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel(r'Transition disk fraction $N_{\rm TD}/(N_{\rm II}+N_{\rm TD})$', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xlim(0, 360)
    plt.xticks(np.arange(0, 361, 20), fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.legend(fontsize=LEGEND_FONTSIZE)
    plt.tight_layout()
    plt.savefig('Metrics/TransitionDiskFractions.png')
    plt.show()
    plt.close()

    #plot 5
    # Added: a bigger figure (it used the small default size), so the bigger axis text fits
    plt.figure(figsize=(10,7))
    plt.scatter(allssources_distance, td_frac,color='tab:blue',s=20, marker = 'o' )

    # Added: linear trendline with a ±1σ band, like the other plots in the Metrics folder
    plot_trendline(allssources_distance, td_frac, deg=1)

    plt.xscale('linear')
    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel('Galactocentric Distance(kpc)', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel(r'Transition disk fraction $N_{\rm TD}/(N_{\rm II}+N_{\rm TD})$', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    # Added: legend so the trendline equation is shown
    plt.legend(fontsize=LEGEND_FONTSIZE)
    plt.tight_layout()
    plt.savefig('Metrics/TransitionDiskFractions_Distance.png')
    plt.show()
    plt.close()


    #plot 6
    # Added: a bigger figure (it used the small default size)
    plt.figure(figsize=(10,6))
    plt.scatter(allssources_distance, frac_class2_class1,color='tab:blue',s=20, marker = 'o')

    # Added: linear trendline with a ±1σ band, like the other plots in the Metrics folder
    plot_trendline(allssources_distance, frac_class2_class1, deg=1)

    plt.xscale('linear')
    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel('Galactocentric Distance(kpc)', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel(r'Evolutionary ratio $N_{\rm II}/N_{\rm I}$', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    # Added: legend so the trendline equation is shown
    plt.legend(fontsize=LEGEND_FONTSIZE)
    plt.tight_layout()
    plt.savefig('Metrics/Classes_Distance.png')
    plt.show()
    plt.close()

def plot_trendline(x, y, deg, color='black', label='Fit'):

    """
    Fit a polynomial of degree `deg` to (x, y), skipping NaN values, and plot it as a dashed
    trendline with a shaded ±1σ band (the standard deviation of the residuals around the fit).
    """

    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    keep = ~(np.isnan(x) | np.isnan(y))
    x, y = x[keep], y[keep]

    z = np.polyfit(x, y, deg)
    p = np.poly1d(z)

    # Trend x-range
    xr = np.linspace(x.min(), x.max(), 200)
    trendline = p(xr)

    # Estimate error as residual spread around the fit → std deviation
    error = np.std(y - p(x))

    # Readable equation, e.g. 'y = -0.000123x^2 + 0.0456x + 3.2100'
    terms = []
    for power, coeff in zip(range(deg, -1, -1), z):
        coeff_str = f"{coeff:.6f}" if power >= 2 else f"{coeff:.3f}"
        terms.append(coeff_str if power == 0 else f"{coeff_str}x" if power == 1 else f"{coeff_str}x^{power}")
    poly_eq = " + ".join(terms).replace("+ -", "- ")

    plt.plot(xr, trendline, '--', linewidth=1.5, color=color, label=f"{label}: y = {poly_eq}")
    plt.fill_between(xr, trendline - error, trendline + error, color=color, alpha=0.15)
