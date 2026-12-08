import csv
from source_object import SourceObject
import math
import statistics
import pandas as pd

def read_wise_csv_file(filepath):
    # Define constants for column indices
    COL_R = 0
    COL_RAJ2000 = 1
    COL_DEJ2000 = 2
    COL_ALLWISE = 3
    COL_RAJ2000_DUPLICATE = 4
    COL_DEJ2000_DUPLICATE = 5
    COL_W1MAG = 7
    COL_E_W1MAG = 8
    COL_W2MAG = 9
    COL_E_W2MAG = 10
    COL_W3MAG = 11
    COL_E_W3MAG = 12
    COL_W4MAG = 13
    COL_E_W4MAG = 14
    COL_JMAG = 15
    COL_E_JMAG = 16
    COL_HMAG = 17
    COL_E_HMAG = 18
    COL_KMAG = 19
    COL_E_KMAG = 20
    COL_SNR1 = 21
    COL_SNR2 = 22
    COL_SNR3 = 23
    COL_SNR4 = 24
    COL_CCF = 25
    COL_QPH = 29

    data = []
    with open(filepath, "r") as file:
        reader = csv.reader(file)
        for source, row in enumerate(reader):
            # Skip the first three rows
            if source < 3:
                continue

            # Map each column to its corresponding property
            data.append(SourceObject(
                r=float(row[COL_R].strip() or math.nan),
                RAJ2000=float(row[COL_RAJ2000].strip() or math.nan),
                DEJ2000=float(row[COL_DEJ2000].strip() or math.nan),
                ALLWISE=row[COL_ALLWISE],
                RAJ2000_DUPLICATE=float(row[COL_RAJ2000_DUPLICATE].strip() or math.nan),
                DEJ2000_DUPLICATE=float(row[COL_DEJ2000_DUPLICATE].strip() or math.nan),
                W1mag=float(row[COL_W1MAG].strip() or math.nan),
                eW1mag=float(row[COL_E_W1MAG].strip() or math.nan),
                W2mag=float(row[COL_W2MAG].strip() or math.nan),
                eW2mag=float(row[COL_E_W2MAG].strip() or math.nan),
                W3mag=float(row[COL_W3MAG].strip() or math.nan),
                eW3mag=float(row[COL_E_W3MAG].strip() or math.nan),
                W4mag=float(row[COL_W4MAG].strip() or math.nan),
                eW4mag=float(row[COL_E_W4MAG].strip() or math.nan),
                Jmag=float(row[COL_JMAG].strip() or math.nan),
                eJmag=float(row[COL_E_JMAG].strip() or math.nan),
                Hmag=float(row[COL_HMAG].strip() or math.nan),
                eHmag=float(row[COL_E_HMAG].strip() or math.nan),
                Kmag=float(row[COL_KMAG].strip() or math.nan),
                eKmag=float(row[COL_E_KMAG].strip() or math.nan),
                snr1=float(row[COL_SNR1].strip() or math.nan),
                snr2=float(row[COL_SNR2].strip() or math.nan),
                snr3=float(row[COL_SNR3].strip() or math.nan),
                snr4=float(row[COL_SNR4].strip() or math.nan),
                ccf=row[COL_CCF],
                qph=row[COL_QPH]
            ))
    return data


def get_standard_deviations_wise(list1, list2):
    diff = [a - b for a, b in zip(list1, list2) if pd.notna(a) and pd.notna(b)]

    sigma = statistics.stdev(diff) if len(diff) > 1 else None
    return sigma


def check_wise_photometric_errors(sourceObjects: list[SourceObject]):
    list_of_good_photometry = []

    for source in sourceObjects:
        if (source.eW1mag < 0.2 and source.eW2mag < 0.2  and source.eW3mag< 0.2):
            list_of_good_photometry.append(source)
    
    return list_of_good_photometry
