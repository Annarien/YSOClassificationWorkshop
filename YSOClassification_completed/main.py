#STEP 0: SET-UP
import definitions as d
import logging
import os
import plots
import logger
import math
import data_notes as data_notes
import source_data_files as source_data  # the three workshop sources: M8, SH2-252 and M42
import save_source_info as save_source_info
import comparison_of_yso_classification as compare


logger.InitializeLogger(logging.INFO)

# Start the summary spreadsheet fresh on every run.
# save_source_info.log_source_to_excel only replaces rows with the same SourceName, so a region that was
# renamed would keep its old row as well and be counted twice in every plot made from the spreadsheet.
# Deleting the file here means it only ever holds the regions from this run.
excel_path = 'Table/all_sources_yso_classes_all.xlsx'
if os.path.exists(excel_path):
    os.remove(excel_path)


# List of all sources (M8, SH2-252 and M42) from source_data_files.py
all_sources = list(source_data.SOURCE_DATA.values())


all_sources_class1 = []
all_sources_class2 = []
all_sources_td = []
all_sources_longitude = []
all_sources_names = []
all_sources_galacto_distance= []

j_mag_class1 = []
j_h_class1 = []
j_mag_class2 = []
j_h_class2 = []
j_mag_td = []
j_h_td = []
j_mag_unclassified = []
j_h_unclassified = []

w1_w2_class1 = []
w1_w2_class2 = []
w1_w2_td = []
w1_w2_unclassified = []
w2_w3_class1 = []
w2_w3_class2 = []
w2_w3_td = []
w2_w3_unclassified = []

# ===== Steps 1-10 run once for each region =====

for source in all_sources:

    # getting source data from source_data_files.py
    longitude_source = source["longitude"]
    latitude_source = source["latitude"]
    distance_kpc_full= source["distance(annual parallax) (kpc)"] #adopted distance
    distance_kpc = source["distance(kpc)"] #for calculations
    spiral_arm = source["spiral_arm"]
    wise_file_path = source["wise_file_path"]
    grey_fits_file = source["grey_fits_file"]
    grey_png_file = source["grey_png_file"]
    output_file = source["output_file"]
    output_data_csv = source["output_data_csv"]
    ionizing_stars_ra = source.get("ionizing_stars_ra", None)
    ionizing_stars_dec = source.get("ionizing_stars_dec", None)
    ionizing_stars_names = source.get("ionizing_stars_names", None)
    ionizing_stars_labels = source.get("ionizing_stars_labels", None)
    sourcename = source["source_name"]
    center_ra = source["center_ra"]
    center_dec = source["center_dec"]
    image_size = source["image_size"]
    v_lsr = source["v_lsr (km/s)"]
    gaia_star_distances = source["gaia_distance_to_star(kpc)"]
    ionizing_stars_types = source.get("ionizing_stars_types", None)

    #STEP 1: READ THE WISE CATALOGUE
    original_data = d.read_wise_csv_file(wise_file_path)
    logger.LogInfo(f"1: Length of Original list: {len(original_data)}")

    #STEP 2: REMOVE SOURCES WITH LARGE ERRORS
    wise_data = d.check_wise_photometric_errors(original_data)
    logger.LogInfo(f"2: Length of Original list after checking photometric errors: {len(wise_data)}")

    #STEP 3: CLASSIFY THE SOURCES
    extragalactic_list = []
    agn_list = []
    shock_list = []
    pah_list = []
    class1_list = []
    class2_list = []
    transition_disk_list = []
    additional_class1_list = []
    additional_class2_list = []
    excess_blue_list = []
    unclassified_list = []

    #STEP 3a: WORK OUT THE σ VALUES
    ew1_list = []
    ew2_list = []
    ew3_list = []
    ek_list = []

    for source in wise_data:
        ew1_list.append(source.eW1mag)
        ew2_list.append(source.eW2mag)
        ew3_list.append(source.eW3mag)
        ek_list.append(source.eKmag)

    sigma1 = d.get_standard_deviations_wise(ew1_list,ew2_list)
    sigma2 = d.get_standard_deviations_wise(ew2_list,ew3_list)
    sigma3 = d.get_standard_deviations_wise(ek_list,ew1_list)

    logger.LogInfo(f"3: Sigma1: {sigma1}")
    logger.LogInfo(f"3: Sigma2: {sigma2}")
    logger.LogInfo(f"3: Sigma3: {sigma3}")

    #STEP 3b: THE DECISION TREE
    for source in wise_data:

        if source.eW1mag > 0.2 or source.eW2mag > 0.2 or source.eW3mag > 0.2 or source.eW4mag > 0.2:
            source.marker = 0

    # Check for extragalactic sources (marker = 1)    
        else:
            if(source.W1mag - source.W2mag) < 0.46 * (source.W2mag - source.W3mag - 1.7) and \
             (source.W1mag - source.W2mag) > -0.06 * (source.W2mag - source.W3mag - 4.67) and \
             (source.W1mag - source.W2mag) < -1 * (source.W2mag - source.W3mag - 5.1) and \
             (source.W1mag - source.W2mag) > 0.48 * (source.W2mag - source.W3mag - 4.1) and \
             source.W2mag > 12 and \
             (source.W2mag - source.W3mag) > 2.3:
                source.marker = 1

            # Check for AGN sources (marker = 2 and 3)
            else:
                if source.W2mag > 1.9 * (source.W2mag - source.W3mag + 3.16) and \
                    source.W2mag > -1.4 * (source.W2mag - source.W3mag - 11.93) and \
                    source.W2mag > 13.5:
                    source.marker = 2
                elif source.W1mag > 1.9 * (source.W2mag - source.W3mag + 2.55) and \
                     source.W1mag > 14:
                    source.marker = 3

                else:
                    # Check for Shock sources (marker = 4)
                    if source.W1mag - source.W2mag > 1 and source.W2mag - source.W3mag < 2:
                        source.marker = 4

                    # Check for PAH sources (marker = 5)
                    elif (source.W1mag - source.W2mag < 1 and source.W2mag - source.W3mag > 4.9) or \
                        (source.W1mag - source.W2mag < 0.25 and source.W2mag - source.W3mag > 4.75):
                        source.marker = 5

                    else:
                        # Check for Class 1 sources (marker = 60)
                        if source.W1mag - source.W2mag > 1 and source.W2mag - source.W3mag > 2:
                            source.marker = 60

                        # Check for Class 2 sources (marker = 70)
                        elif source.W1mag - source.W2mag - (source.eW1mag**2 + source.eW2mag**2)**0.5 > 0.25 and \
                            source.W2mag - source.W3mag - (source.eW2mag**2 + source.eW3mag**2)**0.5 > 1:
                            source.marker = 70

                        else:
                            #check for additional class 2 sources (marker = 71)
                            if source.W1mag - source.W2mag - sigma1 > 0.101 and \
                                source.Kmag - source.W1mag - sigma3 > 0.0 and\
                                source.Kmag - source.W1mag - sigma3 > -2.85714 * (source.W1mag - source.W2mag - 0.101) + 1.05 and \
                                source.W1mag < 13.8:
                                source.marker = 71

                                # check for additional Class 1 sources (marker = 73)
                                if source.Kmag - source.W1mag - sigma3 > -2.85714 * (source.W1mag - source.W2mag - 0.401) + 1.9:
                                    source.marker = 73

                                else:
                                    #check for transition disks (marker = 72)
                                    if (source.eW1mag < 0.2 and source.eW2mag < 0.2 and source.eW4mag < 0.2):
                                        if source.W2mag - source.W4mag > 2.5 and source.W1mag < 14:
                                            source.marker = 72

                                    else:
                                        # Check for excess blue sources (marker = 998)
                                        if source.W1mag - source.W4mag < 4 - 1.7 * (source.W3mag - source.W4mag) + 4.3:
                                            source.marker = 998
                                        else:
                                            source.marker = 999

        #STEP 3c: SORT THE SOURCES INTO LISTS
        if(source.marker == 1):
            extragalactic_list.append(source)
        elif(source.marker == 2):
            agn_list.append(source)
        elif(source.marker == 3):
            agn_list.append(source)
        elif(source.marker == 4):
            shock_list.append(source)
        elif(source.marker == 5):
            pah_list.append(source)
        if(source.marker == 60):
            class1_list.append(source)
        elif(source.marker == 70):
            class2_list.append(source)
        elif(source.marker == 71):
            additional_class2_list.append(source)
        elif(source.marker == 73):
            additional_class1_list.append(source)
        elif(source.marker == 72):
            transition_disk_list.append(source)
        elif(source.marker == 998):
            excess_blue_list.append(source)
        elif(source.marker == 999):
            unclassified_list.append(source)
    
    logger.LogInfo(f"3: Length of Extragalactic list: {len(extragalactic_list)}")
    logger.LogInfo(f"3: Length of AGN list: {len(agn_list)}")
    logger.LogInfo(f"3: Length of Shock list: {len(shock_list)}")
    logger.LogInfo(f"3: Length of PAH list: {len(pah_list)}")
    logger.LogInfo(f"3: Length of Class 1 list: {len(class1_list)}")
    logger.LogInfo(f"3: Length of Class 2 list: {len(class2_list)}")
    logger.LogInfo(f"3: Length of Additional Class 2 list: {len(additional_class2_list)}")
    logger.LogInfo(f"3: Length of Additional Class 1 list: {len(additional_class1_list)}")
    logger.LogInfo(f"3: Length of Transition Disk list: {len(transition_disk_list)}")
    logger.LogInfo(f"3: Length of Excess Blue list: {len(excess_blue_list)}")
   
    #STEP 4: FINAL CLASSES AND PERCENTAGES
    class1_final = class1_list + additional_class1_list                                                                             
    class2_final = class2_list + additional_class2_list

    total_ysos = len(class1_final) + len(class2_final) + len(transition_disk_list)+ len(unclassified_list)

    class1_percent =  round(len(class1_final) / total_ysos * 100, 2)
    class2_percent = round(len(class2_final) / total_ysos * 100, 2)
    td_percent = round(len(transition_disk_list) / total_ysos * 100, 2)
    unclassified_percent = round(len(unclassified_list) / total_ysos * 100, 2)

    #STEP 5: COLOUR DIAGRAMS FOR EACH REGION
    # get the J and J-H magnitudes and WISE colours of the YSOs (used again in Step 11)
    for source in class1_final:
        if source.Jmag > 0 and source.Hmag > 0:
            j_mag_class1.append(source.Jmag)
            j_h_class1.append(source.Jmag - source.Hmag)
            w1_w2_class1.append(source.W1mag - source.W2mag)
            w2_w3_class1.append(source.W2mag - source.W3mag)
    
    for source in class2_final:
        if source.Jmag > 0 and source.Hmag > 0:
            j_mag_class2.append(source.Jmag)
            j_h_class2.append(source.Jmag - source.Hmag)
            w1_w2_class2.append(source.W1mag - source.W2mag)
            w2_w3_class2.append(source.W2mag - source.W3mag)    
    
    for source in transition_disk_list:
        if source.Jmag > 0 and source.Hmag > 0:
            j_mag_td.append(source.Jmag)
            j_h_td.append(source.Jmag - source.Hmag)
            w1_w2_td.append(source.W1mag - source.W2mag)
            w2_w3_td.append(source.W2mag - source.W3mag)    

    for source in unclassified_list:
        if source.Jmag > 0 and source.Hmag > 0:
            j_mag_unclassified.append(source.Jmag)
            j_h_unclassified.append(source.Jmag - source.Hmag)
            w1_w2_unclassified.append(source.W1mag - source.W2mag)
            w2_w3_unclassified.append(source.W2mag - source.W3mag)
    
    plots.plot_w1_w2_vs_w2_w3(wise_data, class1_final, class2_final, transition_disk_list, unclassified_list, sourcename)
    plots.plot_j_vs_j_h(wise_data, extragalactic_list, class1_final, class2_final, transition_disk_list, unclassified_list, sourcename)

    #STEP 6: DISTANCE FROM THE GALACTIC CENTRE
    R_sun = 8.34 # kpc
    l_rad = math.radians(longitude_source)
    b_rad = math.radians(latitude_source)
    R_gal = math.sqrt(R_sun**2 + (distance_kpc*math.cos(b_rad))**2 - 2*R_sun*distance_kpc*math.cos(b_rad)*math.cos(l_rad)) # in kpc

    #STEP 7: WRITE THE LOG AND KEEP THE COUNTS
    logger.LogInfo("______________________________________________")
    logger.LogInfo(f"7: Source Name: {sourcename}")
    logger.LogInfo(f"7: Length of Original list: {len(original_data)}")
    logger.LogInfo(f"7: Length of YSO Count: {total_ysos}")
    logger.LogInfo(f"7: Length of Class 1 final list: {len(class1_final)}")
    logger.LogInfo(f"7: Percentage Class 1 final list: {class1_percent}")
    logger.LogInfo(f"7: Length of Class 2 final list: {len(class2_final)}")
    logger.LogInfo(f"7: Percentage Class 2 final list: {class2_percent}")
    logger.LogInfo(f"7: Length of Transition Disks: {len(transition_disk_list)}")
    logger.LogInfo(f"7: Percentage Transition Disks: {td_percent}")
    logger.LogInfo(f"7: Length of Unclassified list: {len(unclassified_list)}")
    logger.LogInfo(f"7: Percentage Unclassified list: {unclassified_percent}")
    logger.LogInfo(f"7: Galactocentric distance (kpc): {R_gal}") 

    logger.LogInfo("______________________________________________")

    # Creating a list of all sources with their Class 1, Class 2 and Transition Disk counts, for plotting later
    all_sources_class1.append(len(class1_final))
    all_sources_class2.append(len(class2_final))
    all_sources_td.append(len(transition_disk_list))
    all_sources_longitude.append(longitude_source)
    all_sources_names.append(sourcename)
    all_sources_galacto_distance.append(R_gal)

    #STEP 8: PLOT THE YSOS ON THE SKY IMAGE
    plots.plot_to_grey_image(grey_fits_file, grey_png_file, output_file, class1_final, class2_final, transition_disk_list, unclassified_list, sourcename,ionizing_stars_ra, ionizing_stars_dec, ionizing_stars_labels)

    #STEP 9: SAVE THE YSOS TO A CSV FILE
    data_notes.save_class_sources_to_csv(class1_final, class2_final,transition_disk_list, unclassified_list, output_csv = output_data_csv, hii_region=sourcename)

    #STEP 10: ADD A ROW TO THE SUMMARY SPREADSHEET
    if ionizing_stars_names and ionizing_stars_ra and ionizing_stars_dec:
        ionizing_star_coords = [
            f"<{star_name}:{star_type},{ra},{dec}>" for  star_name, star_type, ra, dec in zip(ionizing_stars_names, ionizing_stars_types, ionizing_stars_ra, ionizing_stars_dec)
        ]
        ionizing_star_coords_str = ";".join(ionizing_star_coords)
    else:
        ionizing_star_coords_str = ""

    results = {
        'SourceName': sourcename,
        'GalacticLongitude': longitude_source,
        'GalacticLatitude': latitude_source,
        'CenterRA': center_ra,
        'CenterDec': center_dec,
        'ImageSize': image_size,
        'VLSR (km/s)': v_lsr,
        'Adopted Distance(kpc)': distance_kpc_full,
        'GalactocentricDistance': round(R_gal, 2),
        'SpiralArm': spiral_arm,
        "TotalSources": len(original_data),
        "TotalYSOs": total_ysos, # this include class1, class2, transition disks and unclassified
        'Class1Count': len(class1_final),
        'Class1Percentage': class1_percent,
        'Class2Count': len(class2_final),
        'Class2Percentage': class2_percent,
        'TransitionDiskCount': len(transition_disk_list),
        'TransitionDiskPercentage': td_percent,
        'UnclassifiedCount': len(unclassified_list),
        'UnclassifiedPercentage': unclassified_percent,
        'ExtragalacticCount': len(extragalactic_list),
        'AGNCount': len(agn_list),
        'ShockCount': len(shock_list),
        'PAHCount': len(pah_list),
        'ExcessBlueCount': len(excess_blue_list),
        'IonizingStars': ionizing_star_coords_str,
        "Gaia Star Distances (kpc)": gaia_star_distances,
    }

    # Save this region's results as a row in the summary spreadsheet
    save_source_info.log_source_to_excel(results, excel_path=excel_path)

# ===== After the loop: Steps 11-13 compare all the regions =====

#STEP 11: COLOUR DIAGRAMS FOR ALL REGIONS
# Plotting color-color and colour-magnitude diagrams for all YSOs in all regions
plots.plot_j_vs_j_h_all_sources(j_mag_class1, j_h_class1, j_mag_class2, j_h_class2, j_mag_td, j_h_td, j_mag_unclassified, j_h_unclassified)
plots.plot_w1_w2_vs_w2_w3_all_sources(w1_w2_class1, w2_w3_class1, w1_w2_class2, w2_w3_class2, w1_w2_td, w2_w3_td, w1_w2_unclassified, w2_w3_unclassified)

#STEP 12: COMPARE THE REGIONS
compare.fractions_of_classes(all_sources_class1, all_sources_class2, all_sources_td, all_sources_galacto_distance, all_sources_longitude, all_sources_names)

#STEP 13: TRENDS FROM THE SPREADSHEET
# YSO percentages vs Galactic latitude and Galactic longitude (0-360 degrees)
plots.plot_yso_percentage_vs_latitude_0_50_scatter(excel_path)
plots.plot_yso_percentage_vs_longitude_0_360_scatter(excel_path)

# YSO percentages vs Galactocentric distance, with the region names written next to the points
# (saved with '_with_names' at the end of the file name)
plots.plot_yso_percentage_vs_galactocentric_distance_scatter(excel_path, show_names=True)
