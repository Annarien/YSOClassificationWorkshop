# Source information for the three regions used in the workshop: M8, SH2-252 and M42.
# M8 is copied from middle_source_file_info.py; SH2-252 and M42 are copied from outer_source_file_info.py.

# Dictionary containing info for each source
SOURCE_DATA = {

    "M8": {
        "source_name": "M8",
        "longitude": 6.41739384, #galactic longitude
        "latitude": -1.88237516,
        "center_ra": 271.070,
        "center_dec": -24.342,
        "image_size": "33' x 33'",
        "v_lsr (km/s)": 5.7,
        "distance(annual parallax) (kpc)": '1.127+0.405-0.176', #gaia
        "distance(kpc)":  1.127, # in ly
        "spiral_arm": "Carina-Sagittarius",
        "group": "Middle",
        "wise_file_path": "M8/lagoon-311wise2012-noconstraints-33arcmin-6641.csv",
        "grey_fits_file": 'M8/m8-image_WISE-AllSky-W3-inverted-heat.fits',
        "grey_png_file": 'M8/m8-image_WISE-AllSky-W3-inverted-heat.png',
        "output_file": 'M8/m8-Final_Heat.png',
        "output_data_csv": 'M8/m8_class_sources.csv',
        "ionizing_stars_names": ['M8E-IR','HD165052','9 Sagittarii','Herchel 36'], #1=M8E-IR, 2=HD165052, 3=9 Sagittarii, 4=Herchel 36
        "ionizing_stars_labels": ['1','2','3','4'], #1=M8E-IR, 2=HD165052, 3=9 Sagittarii, 4=Herchel 36
        "ionizing_stars_ra": [ 271.2220833, 271.29396, 270.96852, 270.918],
        "ionizing_stars_dec": [ -24.4450833, -24.39857, -24.36073,-24.37857],
        "gaia_distance_to_star(kpc)": ["0.947+0.787-0.216","1.236+0.076-0.068","1.156+0.149-0.119","1.17+0.608-0.301"],
        "ionizing_stars_types": ["", "O6.5V((f))z C", "O4V((f))z C", "O8V+ C"]
    },

    "SH2-252": {
        "source_name": "SH2-252",
        "longitude": 190.27215343, #galactic longitude
        "latitude": 1.00428323,
        "center_ra": 92.274,
        "center_dec": 20.55,
        "image_size": "40' x 40'",
        "v_lsr (km/s)": 8.0,
        "distance(annual parallax) (kpc)": '2.10 +- 0.03',
        "distance(kpc)":  2.10, # in ly
        "spiral_arm": "Perseus",
        "group": "Outer",
        "wise_file_path": "sh2-252/mhn_311_cutri2012_no_constraints_5390.csv",
        "grey_fits_file": "sh2-252/mhn_spitzer_mips-inverted-heat.fits",
        "grey_png_file": "sh2-252/mhn_spitzer_mips-inverted-heat.png",
        "output_file": "sh2-252/mhn-Final_Heat.png",
        "output_data_csv": "sh2-252/mhn_class_sources.csv",
        "ionizing_stars_labels": ['1', '2'], # 1 = 'HD42088', 2 = 'IRAS 06047+2040'
        "ionizing_stars_names": ['HD42088', 'IRAS 06047+2040'],
        "ionizing_stars_ra": [92.41489, 91.938],
        "ionizing_stars_dec": [20.487625, 20.6604],
        "gaia_distance_to_star(kpc)": ["1.664+0.189-0.155",""],
        "ionizing_stars_types": ["O6V((f))z C ", "O6V"],
        #"gaia_distance_ly":1.664*3261.56
    },

    "M42": {
        "source_name": "M42",
        "longitude": 209.27865534, #galactic longitude
        "latitude": -18.82470736,
        "center_ra": 83.820,
        "center_dec": -5.391,
        "image_size": "30' x 30'",
        "v_lsr (km/s)": 1.8,
        "distance(annual parallax) (kpc)": '0.42 +- 0.01',
        "distance(kpc)":  0.42, # in ly
        "spiral_arm": "Orion Spur",
        "group": "Outer",
        "wise_file_path": "m42/orion_311cutri2012_noconstraints_2527 copy.csv",
        "grey_fits_file": 'm42/orion_spitzer-irac4-inverted-heat-asinh-zscale.fits',
        "grey_png_file": 'm42/orion_spitzer-irac4-inverted-heat-asinh-zscale.png',
        "output_file": 'm42/orion-Final_Heat.png',
        "output_data_csv": 'm42/m42_class_sources.csv',
        "ionizing_stars_labels": ['1','2','3'],#1: TCC51, 2: HD 37041, 3: HD 37061
        "ionizing_stars_names": ['TCC51','HD 37041','HD 37061'],#1: TCC51, 2: HD 37041, 3: HD 37061
        "ionizing_stars_ra": [083.81652250,083.8454218326100,083.8806871020500],
        "ionizing_stars_dec": [-05.38962747,-05.4160646200300,-05.2673839067200],
        "gaia_distance_to_star(kpc)": ["0.308+0.535-0.0395","0.4538+0.0689-0.0531", "0.516+0.0111-0.0107"],
        "ionizing_stars_types": ["", "O9.5IVp C", "O9.5V C"],
    },
}
