from source_object import SourceObject
from matplotlib import pyplot as plt
import aplpy
from astropy.io import fits
from astropy.wcs import WCS
import pandas as pd
import numpy as np
import matplotlib.ticker as ticker

# Added: text sizes used on all the plots, so the axis labels, tick numbers and legends are easy to read.
# Change these numbers to make the text bigger or smaller on every plot at once.
# (Before: axis labels 12-14, tick numbers 10-12 and legends 9-12.)
AXIS_LABEL_FONTSIZE = 18
TICK_LABEL_FONTSIZE = 15
LEGEND_FONTSIZE = 13

# Added: small text size for the region names on the '_with_names' copies of the plots
NAME_FONTSIZE = 6

def add_source_names(x_values, y_values, names, color='black'):

    """
    Write each region's name next to its point, in small text (NAME_FONTSIZE).
    Only used for the '_with_names' copies of the plots, which are kept for reference.
    Points with a missing value (NaN) are skipped.
    """

    for x, y, name in zip(x_values, y_values, names):
        if not (pd.isna(x) or pd.isna(y)):
            plt.annotate(name, (x, y), fontsize=NAME_FONTSIZE, color=color, ha='right', va='bottom')

def with_names(output_path, show_names):

    """
    Return the file name for the '_with_names' copy of a plot (e.g. 'plot.png' -> 'plot_with_names.png')
    when show_names is True, or the normal file name when it is False.
    """

    if show_names:
        return output_path.replace('.png', '_with_names.png')
    return output_path

def add_quadrant_lines():

    """
    Draw dotted vertical lines at l = 90, 180 and 270 degrees on a Galactic longitude (0-360 degrees) plot,
    marking the borders between the four Galactic quadrants:
    Quadrant 1: 0-90, Quadrant 2: 90-180, Quadrant 3: 180-270, Quadrant 4: 270-360 degrees.
    The lines have no label, so they do not appear in the legend.
    """

    # Changed: colour from 'grey' to 'black' and line width from 1.2 to 1.5, so the lines are darker
    # Changed: line style from dotted (':') to solid ('-')
    for quadrant_border in (90, 180, 270):
        plt.axvline(quadrant_border, color='black', linestyle='-', linewidth=1.5, zorder=0)


def plot_to_grey_image(greyscale_fits_file, grey_png_file, outputfile, sourceObjects: list[SourceObject], sourceObjects2: list[SourceObject], sourceObjects3: list[SourceObject], sourceObjects4: list[SourceObject],
                       sourcename, ionizing_stars_ra=None, ionizing_stars_dec=None, ionizing_stars_labels=None):

    class1_ra = []
    class1_dec = []
    class2_ra = []
    class2_dec = []
    td_ra = []
    td_dec = []
    unclassified_ra = []
    unclassified_dec = []

    for source in sourceObjects:
        class1_ra.append(source.RAJ2000)
        class1_dec.append(source.DEJ2000)

    for source in sourceObjects2:
        class2_ra.append(source.RAJ2000)
        class2_dec.append(source.DEJ2000)

    for source in sourceObjects3:
        td_ra.append(source.RAJ2000)
        td_dec.append(source.DEJ2000)  

    for source in sourceObjects4:
        unclassified_ra.append(source.RAJ2000)
        unclassified_dec.append(source.DEJ2000)
   
    fig = aplpy.FITSFigure(greyscale_fits_file)

    fig.set_xaxis_coord_type('scalar')
    fig.set_yaxis_coord_type('scalar')
    
    fig.show_rgb(grey_png_file)
    
    outline_extra_width = 0.6
    for ra, dec, colour, marker, line_width, label in [
        (class1_ra, class1_dec, 'magenta', 's', 1.3, 'Class I'),
        (class2_ra, class2_dec, 'limegreen', 'o', 1.3, 'Class II'),
        (td_ra, td_dec, 'dodgerblue', '^', 2.0, 'Transition Disks'),
        (unclassified_ra, unclassified_dec, 'darkviolet', 'D', 1.3, 'Unclassified'),
    ]:
        # Thin black outline (drawn first, underneath)
        fig.show_markers(ra, dec, marker=marker, s=30, edgecolor='black', facecolor='none', linewidths=line_width + outline_extra_width)
        # Coloured marker (drawn on top)
        fig.show_markers(ra, dec, marker=marker, s=30, label=label, edgecolor=colour, facecolor='none', linewidths=line_width)


    # Open FITS file
    hdul = fits.open(greyscale_fits_file)
    header = hdul[0].header
    wcs = WCS(header)
    # Added: close the FITS file once the header has been read, so it is not left open for every region
    hdul.close()

    # Image size (in pixels)
    nx = header["NAXIS1"]
    ny = header["NAXIS2"]

    # Pixel corners 
    corners = [
        [0, 0],
        [nx, 0],
        [0, ny],
        [nx, ny],
    ]

    # Convert pixel → world (RA, Dec)
    world = wcs.all_pix2world(corners, 0)

    # Extract RA and Dec arrays
    ra_vals = world[:, 0]
    dec_vals = world[:, 1]

    # Min/max
    ra_min, ra_max = ra_vals.min(), ra_vals.max()
    dec_min, dec_max = dec_vals.min(), dec_vals.max()

    ra_span = ra_max - ra_min
    dec_span = dec_max - dec_min

    # Use a small fraction of span as offset
    ra_offset = 0.01 * ra_span
    dec_offset = 0.01 * dec_span
    
    if ionizing_stars_ra and ionizing_stars_dec:
        fig.show_markers(ionizing_stars_ra, ionizing_stars_dec, color = 'yellow', marker = '*', s=300, label='Ionizing Stars', facecolor = 'yellow', edgecolor = 'black', linewidths=0.5)
        if ionizing_stars_labels:
            for i, (label, ra, dec) in enumerate(zip(ionizing_stars_labels, ionizing_stars_ra, ionizing_stars_dec)):
                fig.add_label(
                    ra + ra_offset, dec + dec_offset,  # always same relative spacing
                    label,
                    color='yellow',
                    size=10,
                    weight='bold',
                    horizontalalignment='center',
                    verticalalignment='bottom'
                )
          

    # Make the tick labels larger
    fig.tick_labels.set_font(size=14)
    
    # Increase axis label font size
    fig.axis_labels.set_font(size=14)
    
    output_image = (outputfile)
    fig.save(output_image)
    # Added: close the figure after saving. Before, each region's image stayed open in memory
    # until main.py finished (50 figures at once). Closing it does not change the saved image.
    fig.close()


def plot_j_vs_j_h_all_sources(class1_j, class1_j_h, class2_j, class2_j_h, td_j, td_j_h, uc_j, uc_j_h):
    plt.figure(figsize=(8, 6))
    plt.scatter(class1_j_h, class1_j, label='Class I', color='red', s=10, marker='*')
    plt.scatter(class2_j_h, class2_j, label='Class II', color='green', s=15, marker='+')
    plt.scatter(td_j_h, td_j, label='TD', color='blue', s=10, marker='o', facecolor='none')
    plt.scatter(uc_j_h, uc_j, label='Unclassified', color='orange', s=15, marker='x')
    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel('J - H', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel('J', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.gca().invert_yaxis()
    plt.legend(fontsize=LEGEND_FONTSIZE)
    plt.tight_layout()
    plt.savefig('J_vs_J-H_Images/j_vs_j_h_all_sources.png')
    plt.close()

def plot_w1_w2_vs_w2_w3_all_sources(class1_w1_w2, class1_w2_w3, class2_w1_w2, class2_w2_w3, td_w1_w2, td_w2_w3, uc_w1_w2, uc_w2_w3):
    plt.figure(figsize=(8, 6))
    plt.scatter(class1_w2_w3, class1_w1_w2, label='Class I', color='red', s=10, marker='*')
    plt.scatter(class2_w2_w3, class2_w1_w2, label='Class II', color='green', s=15, marker='+')
    plt.scatter(td_w2_w3, td_w1_w2, label='TD', color='blue', s=10, marker='o', facecolor='none')
    plt.scatter(uc_w2_w3, uc_w1_w2, label='Unclassified', color='orange', s=15, marker='x')
    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel('W2 - W3', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel('W1 - W2', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.legend(fontsize=LEGEND_FONTSIZE)
    plt.tight_layout()
    plt.savefig('W1_W2_vs_W2_W3_Images/w1_w2_vs_w2_w3_all_sources.png')
    plt.close()
 
def plot_w1_w2_vs_w2_w3(wise_data, class1_final, class2_final, transition_disk_list, unclassified_list, sourcename):


    wise_data_w1_w2 = [src.W1mag - src.W2mag for src in wise_data]
    wise_data_w2_w3 = [src.W2mag - src.W3mag for src in wise_data]

    class1_w1_w2 = [src.W1mag - src.W2mag for src in class1_final]
    class1_w2_w3 = [src.W2mag - src.W3mag for src in class1_final]

    class2_w1_w2 = [src.W1mag - src.W2mag for src in class2_final]
    class2_w2_w3 = [src.W2mag - src.W3mag for src in class2_final]

    transition_disk_w1_w2 = [src.W1mag - src.W2mag for src in transition_disk_list]
    transition_disk_w2_w3 = [src.W2mag - src.W3mag for src in transition_disk_list]

    unclassified_w1_w2 = [src.W1mag - src.W2mag for src in unclassified_list]
    unclassified_w2_w3 = [src.W2mag - src.W3mag for src in unclassified_list]

    # === Plotting ===
    plt.figure(figsize=(8, 6))
    plt.scatter(wise_data_w2_w3, wise_data_w1_w2, label='All Sources', color='lightgrey', s=20, alpha=0.5)
    plt.scatter(class1_w2_w3, class1_w1_w2, label='Class I YSOs', color='red', s=20, marker='*')
    plt.scatter(class2_w2_w3, class2_w1_w2, label='Class II YSOs', color='green', s=20, marker='+')
    plt.scatter(transition_disk_w2_w3, transition_disk_w1_w2, label='Transition Disks', color='orange', s=20, marker='o')
    plt.scatter(unclassified_w2_w3, unclassified_w1_w2, label='Unclassified', color='purple', s=20, marker='x')

    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel('W2 - W3', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel('W1 - W2', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    # Removed plt.grid(True): no grey grid in the background of the scatter plots
    plt.legend(fontsize=LEGEND_FONTSIZE)
    plt.tight_layout()
    plt.savefig(f"W1_W2_vs_W2_W3_Images/w1_w2_vs_w2_w3_{sourcename}.png")
    plt.close()


def plot_j_vs_j_h(wise_data, extragalactic_list, class1_final, class2_final, transition_disk_list, unclassified_list, sourcename):

    # Compute colors
    
    wise_data_j = [src.Jmag for src in wise_data]
    wise_data_j_h = [src.Jmag - src.Hmag for src in wise_data]

    class1_j= [src.Jmag for src in class1_final]
    class1_j_h = [src.Jmag - src.Hmag for src in class1_final]

    class2_j = [src.Jmag for src in class2_final]
    class2_j_h = [src.Jmag - src.Hmag for src in class2_final]

    transition_disk_j = [src.Jmag for src in transition_disk_list]
    transition_disk_j_h = [src.Jmag - src.Hmag for src in transition_disk_list]

    unclassified_j = [src.Jmag for src in unclassified_list]
    unclassified_j_h = [src.Jmag - src.Hmag for src in unclassified_list]

    # === Plotting ===
    plt.figure(figsize=(8, 6))
    plt.scatter(wise_data_j_h, wise_data_j, label='All Sources', color='lightgrey', s=20, alpha=0.5)
    plt.scatter(class1_j_h, class1_j, label='Class I YSOs', color='red', s=20, marker='*')
    plt.scatter(class2_j_h, class2_j, label='Class II YSOs', color='green', s=20, marker='+')
    plt.scatter(transition_disk_j_h, transition_disk_j, label='Transition Disks', color='orange', s=20, marker='o')
    plt.scatter(unclassified_j_h, unclassified_j, label='Unclassified', color='purple', s=20, marker='x')

    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel('J - H', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel('J', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    # Removed plt.grid(True): no grey grid in the background of the scatter plots
    plt.legend(fontsize=LEGEND_FONTSIZE)
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.savefig(f"J_vs_J-H_Images/j_vs_j_h_{sourcename}.png")
    plt.close()

def plot_yso_percentage_vs_latitude_0_50_scatter (excel_path):

    """
    Plot Class 1 and Class 2 percentage vs galactic latitude(0-50 degrees).
    Sort latitudes in descending order.
    """

    df = pd.read_excel(excel_path)

    latitudes = []
    class1_percent = []
    class2_percent = []
    td_percent = []
    unclassified_percent = []
    names = []

    for row in df.itertuples():
        latitudes.append(row.GalacticLatitude)
        class1_percent.append(row.Class1Percentage)
        class2_percent.append(row.Class2Percentage)
        td_percent.append(row.TransitionDiskPercentage)
        unclassified_percent.append(row.UnclassifiedPercentage)
        names.append(row.SourceName)

    # Sort by latitude descending
    sorted_data = sorted(zip(latitudes, class1_percent, class2_percent, td_percent, unclassified_percent, names), reverse=True)
    sorted_latitudes, sorted_class1_percent, sorted_class2_percent, sorted_td_percent, sorted_unclassified_percent, sorted_names = zip(*sorted_data)

    plt.figure(figsize=(10, 6))
    # Scatter points (no connecting lines)
    plt.scatter(sorted_latitudes, sorted_class1_percent, s=30, color='red', label='Class I Percentage', marker='o')
    plt.scatter(sorted_latitudes, sorted_class2_percent, s=30, color='green', label='Class II Percentage', marker='*')
    plt.scatter(sorted_latitudes, sorted_td_percent, s=30, color='blue', label='Transition Disk Percentage', marker='s')
    plt.scatter(sorted_latitudes, sorted_unclassified_percent, s=30, color='orange', label='Unclassified Percentage', marker='^')

    # Add a straight-line (degree 1) fit for each class, shown as a shaded ±1σ band
    for y, color in [
        (sorted_class1_percent, 'red'),
        (sorted_class2_percent, 'green'),
        (sorted_td_percent, 'blue'),
        (sorted_unclassified_percent, 'orange')
    ]:
        # Convert to numpy arrays
        x = np.array(sorted_latitudes)
        y_arr = np.array(y)

        z = np.polyfit(x, y_arr, 1)
        p = np.poly1d(z)

        # Trend x-range
        xr = np.linspace(x.min(), x.max(), 200)
        trendline = p(xr)

        # Estimate error as residual spread → std deviation
        residuals = y_arr - p(x)
        error = np.std(residuals)

        # Plot shaded confidence band
        plt.fill_between(xr, trendline - error, trendline + error, color=color, alpha=0.18)

    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel('Galactic Latitude (b) (deg)', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel('Percentage (%)', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.xlim(-20, 8)
    plt.ylim(0, 130)

    # Make y-axis interval smaller than 20%
    plt.gca().yaxis.set_major_locator(ticker.MultipleLocator(10))

    # Make x-axis interval smaller for more detail
    plt.gca().xaxis.set_major_locator(ticker.MultipleLocator(10))

    plt.legend(fontsize=LEGEND_FONTSIZE)
    plt.tight_layout()
    plt.savefig('Trends/scatter_yso_percentage_vs_latitude_abs_0_180_deg1__all_with_error.png')
    plt.close()


def plot_yso_percentage_vs_galactocentric_distance_scatter(excel_path, show_names=False):

    df = pd.read_excel(excel_path)

    distance = []
    class1_percent = []
    class2_percent = []
    td_percent = []
    unclassified_percent = []
    names = []

    for row in df.itertuples():
        distance.append(row.GalactocentricDistance)
        class1_percent.append(row.Class1Percentage)
        class2_percent.append(row.Class2Percentage)
        td_percent.append(row.TransitionDiskPercentage)
        unclassified_percent.append(row.UnclassifiedPercentage)
        names.append(row.SourceName)

    # Sort by distance descending
    sorted_data = sorted(zip(distance, class1_percent, class2_percent, td_percent, unclassified_percent, names), reverse=True)
    sorted_distance, sorted_class1_percent, sorted_class2_percent, sorted_td_percent, sorted_unclassified_percent, sorted_names = zip(*sorted_data)

    plt.figure(figsize=(10, 6))

    plt.scatter(sorted_distance, sorted_class1_percent, s=30, color='red', label='Class I Percentage', marker='o')
    plt.scatter(sorted_distance, sorted_class2_percent, s=30, color='green', label='Class II Percentage', marker='*')
    plt.scatter(sorted_distance, sorted_td_percent, s=30, color='blue', label='Transition Disk Percentage', marker='s')
    plt.scatter(sorted_distance, sorted_unclassified_percent, s=30, color='orange', label='Unclassified Percentage', marker='^')

    # Trendlines + shaded error regions, with their equations in the legend
    legend_equations = []

    for y, color, label in [
        (sorted_class1_percent, 'red', 'Class I'),
        (sorted_class2_percent, 'green', 'Class II'),
        (sorted_td_percent, 'blue', 'Transition Disk'),
        (sorted_unclassified_percent, 'orange', 'Unclassified')
    ]:
        # Convert to numpy arrays
        x = np.array(sorted_distance)
        y_arr = np.array(y)

        # Straight-line (degree 1) fit
        z = np.polyfit(x, y_arr, 1)
        p = np.poly1d(z)

        # Trend x-range
        xr = np.linspace(x.min(), x.max(), 200)
        trendline = p(xr)

        # Estimate error as residual spread → std deviation
        residuals = y_arr - p(x)
        error = np.std(residuals)

        # Upper/lower bounds for shading
        y_upper = trendline + error
        y_lower = trendline - error

        # Plot trendline
        plt.plot(xr, trendline, '--', linewidth=1.5, color=color)

        # Plot shaded confidence band
        plt.fill_between(xr, y_lower, y_upper, color=color, alpha=0.18)

        # Build readable polynomial equation string from coefficients and store for legend
        actual_deg = len(z) - 1
        coeffs = [float(c) for c in z]
        terms = []
        for i, coeff in enumerate(coeffs):
            power = actual_deg - i
            coeff_str = f"{coeff:.3f}"
            if power == 0:
                term = f"{coeff_str}"
            elif power == 1:
                term = f"{coeff_str}x"
            else:
                term = f"{coeff_str}x^{power}"
            terms.append(term)
        poly_eq = " + ".join(terms).replace("+ -", "- ")
        legend_equations.append(f"{label}: y = {poly_eq}")

    # Axis formatting
    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel('Galacticocentric Distance (kpc)', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel('Percentage (%)', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.xlim(0, 13) #change to 0-12 for all sources
    plt.ylim(0, 130)

    # Make y-axis interval smaller than 20%
    plt.gca().yaxis.set_major_locator(ticker.MultipleLocator(10))
    # Make x-axis interval smaller for more detail
    plt.gca().xaxis.set_major_locator(ticker.MultipleLocator(1))

    # Legend shows the trendline equations
    plt.legend(legend_equations, fontsize=LEGEND_FONTSIZE)

    plt.tight_layout()
    # Added: for the '_with_names' copy only, write the region names next to the points in small text
    if show_names:
        add_source_names(sorted_distance, sorted_class1_percent, sorted_names, 'red')
        add_source_names(sorted_distance, sorted_class2_percent, sorted_names, 'green')
        add_source_names(sorted_distance, sorted_td_percent, sorted_names, 'blue')
        add_source_names(sorted_distance, sorted_unclassified_percent, sorted_names, 'orange')
    plt.savefig(with_names('Trends/scatter_yso_percentage_vs_galactocentric_distance__deg1_all_with_error.png', show_names))
    plt.close()


def plot_yso_percentage_vs_longitude_0_360_scatter (excel_path):

    """
    Plot Class I, Class II, TD and Unclassified percentages vs galactic longitude (0-360 degrees).
    Unlike the |l| (0-180) plot, longitudes are kept as-is so sources at l > 180 stay on their own side.
    """

    df = pd.read_excel(excel_path)

    longitudes = []
    class1_percent = []
    class2_percent = []
    td_percent = []
    unclassified_percent = []
    names = []

    for row in df.itertuples():
        longitudes.append(row.GalacticLongitude % 360)
        class1_percent.append(row.Class1Percentage)
        class2_percent.append(row.Class2Percentage)
        td_percent.append(row.TransitionDiskPercentage)
        unclassified_percent.append(row.UnclassifiedPercentage)
        names.append(row.SourceName)

    # Sort by longitude descending
    sorted_data = sorted(zip(longitudes, class1_percent, class2_percent, td_percent, unclassified_percent, names), reverse=True)
    sorted_longitudes, sorted_class1_percent, sorted_class2_percent, sorted_td_percent, sorted_unclassified_percent, sorted_names = zip(*sorted_data)

    plt.figure(figsize=(14, 6))
    # Scatter points (no connecting lines)
    plt.scatter(sorted_longitudes, sorted_class1_percent, s=30, color='red', label='Class I Percentage', marker='o')
    plt.scatter(sorted_longitudes, sorted_class2_percent, s=30, color='green', label='Class II Percentage', marker='*')
    plt.scatter(sorted_longitudes, sorted_td_percent, s=30, color='blue', label='Transition Disk Percentage', marker='s')
    plt.scatter(sorted_longitudes, sorted_unclassified_percent, s=30, color='orange', label='Unclassified Percentage', marker='^')

    # Add trendlines and equations
    legend_equations = []
    for y, color, label in [
        (sorted_class1_percent, 'red', 'Class I'),
        (sorted_class2_percent, 'green', 'Class II'),
        (sorted_td_percent, 'blue', 'Transition Disk'),
        (sorted_unclassified_percent, 'orange', 'Unclassified')
    ]:
        x = np.array(sorted_longitudes)
        y_arr = np.array(y)

        # Second-degree (quadratic) fit
        z = np.polyfit(x, y_arr, 2)
        p = np.poly1d(z)

        # Trend x-range
        xr = np.linspace(x.min(), x.max(), 200)
        trendline = p(xr)

        # Estimate error as residual spread around the quadratic → std deviation
        residuals = y_arr - p(x)
        error = np.std(residuals)

        # Plot trendline and shaded band (band follows the curve)
        plt.plot(xr, trendline, '--', linewidth=1.5, color=color)
        plt.fill_between(xr, trendline - error, trendline + error, color=color, alpha=0.18)

        poly_eq = f"{z[0]:.6f}x^2 + {z[1]:.3f}x + {z[2]:.3f}".replace("+ -", "- ")
        legend_equations.append(f"{label}: y = {poly_eq}")

    # Added: lines marking the four Galactic quadrants (at 90, 180 and 270 degrees)
    add_quadrant_lines()

    # Changed: bigger axis, tick and legend text so it is easier to read (sizes are set at the top of plots.py)
    plt.xlabel('Galactic Longitude (l) (deg)', fontsize=AXIS_LABEL_FONTSIZE)
    plt.ylabel('Percentage (%)', fontsize=AXIS_LABEL_FONTSIZE)
    plt.xticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.yticks(fontsize=TICK_LABEL_FONTSIZE)
    plt.xlim(0, 360)
    plt.ylim(0, 130)

    plt.gca().yaxis.set_major_locator(ticker.MultipleLocator(10))
    plt.gca().xaxis.set_major_locator(ticker.MultipleLocator(20))

    plt.legend(legend_equations, fontsize=LEGEND_FONTSIZE)
    plt.tight_layout()
    plt.savefig('Trends/scatter_yso_percentage_vs_longitude_0_360_deg2_all_with_error.png')
    plt.close()
