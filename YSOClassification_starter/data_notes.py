# code to make machine readable data that captures all Class 1, 2, Transition DIsks and Unclassified Sources

import csv
import os

def get_class1_rows(class1_list):
    """
    Returns a list of rows for Class 1 sources.
    Each row: [YSO Number, RA, Declination, Class, W1mag, eW1mag, W2mag, eW2mag, W3mag, eW3mag, W4mag, eW4mag, Jmag, eJmag, Hmag, eHmag, Kmag, eKmag]
    """
    rows = []
    for idx, source in enumerate(class1_list, start=1):
        rows.append([
            idx,
            source.RAJ2000,
            source.DEJ2000,
            1,
            source.W1mag,
            source.eW1mag,
            source.W2mag,
            source.eW2mag,
            source.W3mag,
            source.eW3mag,
            source.W4mag,
            source.eW4mag,
            source.Jmag,
            source.eJmag,
            source.Hmag,
            source.eHmag,
            source.Kmag,
            source.eKmag
        ])
    return rows

def get_class2_rows(class2_list, offset=0):
    """
    Returns a list of rows for Class 2 sources.
    Each row: [YSO Number, RA, Declination, Class, W1mag, eW1mag, W2mag, eW2mag, W3mag, eW3mag, W4mag, eW4mag, Jmag, eJmag, Hmag, eHmag, Kmag, eKmag]
    The YSO Number starts from offset+1.
    """
    rows = []
    for idx, source in enumerate(class2_list, start=1):
        rows.append([
            offset + idx,
            source.RAJ2000,
            source.DEJ2000,
            2,
            source.W1mag,
            source.eW1mag,
            source.W2mag,
            source.eW2mag,
            source.W3mag,
            source.eW3mag,
            source.W4mag,
            source.eW4mag,
            source.Jmag,
            source.eJmag,
            source.Hmag,
            source.eHmag,
            source.Kmag,
            source.eKmag
        ])
    return rows

def get_transition_disk_rows(transition_disk_list, offset=0):
    """
    Returns a list of rows for Transition Disk sources.
    Each row: [YSO Number, RA, Declination, Class, W1mag, eW1mag, W2mag, eW2mag, W3mag, eW3mag, W4mag, eW4mag, Jmag, eJmag, Hmag, eHmag, Kmag, eKmag]
    The YSO Number starts from offset+1.
    """
    rows = []
    for idx, source in enumerate(transition_disk_list, start=1):
        rows.append([
            offset + idx,
            source.RAJ2000,
            source.DEJ2000,
            'TD', # Transition Disk
            source.W1mag,
            source.eW1mag,
            source.W2mag,
            source.eW2mag,
            source.W3mag,
            source.eW3mag,
            source.W4mag,
            source.eW4mag,
            source.Jmag,
            source.eJmag,
            source.Hmag,
            source.eHmag,
            source.Kmag,
            source.eKmag
        ])
    return rows

def get_unclassified_rows(unclassified_list, offset=0):
    """
    Returns a list of rows for Unclassified sources.
    Each row: [YSO Number, RA, Declination, Class, W1mag, eW1mag, W2mag, eW2mag, W3mag, eW3mag, W4mag, eW4mag, Jmag, eJmag, Hmag, eHmag, Kmag, eKmag]
    The YSO Number starts from offset+1.
    """
    rows = []
    for idx, source in enumerate(unclassified_list, start=1):
        rows.append([
            offset + idx,
            source.RAJ2000,
            source.DEJ2000,
            'U',  # Unclassified
            source.W1mag,
            source.eW1mag,
            source.W2mag,
            source.eW2mag,
            source.W3mag,
            source.eW3mag,
            source.W4mag,
            source.eW4mag,
            source.Jmag,
            source.eJmag,
            source.Hmag,
            source.eHmag,
            source.Kmag,
            source.eKmag
        ])
    return rows

def save_class_sources_to_csv(class1_list, class2_list, transition_disk_list, unclassified_list, output_csv, hii_region):
    """
    Save Class 1 and Class 2 sources to a single CSV file.
    """
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)

    class1_rows = get_class1_rows(class1_list)
    class2_rows = get_class2_rows(class2_list, offset=len(class1_rows))
    transition_rows = get_transition_disk_rows(transition_disk_list, offset=len(class1_rows) + len(class2_rows))
    unclassified_rows  = get_unclassified_rows(unclassified_list, offset=len(class1_rows) + len(class2_rows) + len(transition_rows))
    with open(output_csv, mode='w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['HII Region: '+ hii_region])
        writer.writerow([
            'YSO Number', 'RA', 'Declination', 'Class',
            'W1mag', 'eW1mag', 'W2mag', 'eW2mag', 'W3mag', 'eW3mag', 'W4mag', 'eW4mag', 'Jmag', 'eJmag', 'Hmag','eHmag', 'Kmag','eKmag'
        ])
        writer.writerows(class1_rows + class2_rows+transition_rows + unclassified_rows)
