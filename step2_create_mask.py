import os
import numpy as np
import pydicom
from skimage.filters import threshold_multiotsu




path = r'C:\LSP\2024-2025\Magdeburg\Datenauswertung\Flussmessung\25_07_08-12_33_34-DST-1_3_12_2_1107_5_2_19_45007\scans\Q1p3_v8\maglow\flowdata\mag\22-BEAT_FQ_3D_1iso_fov256_v8_Q1p3\resources\DICOM\files'
mask_folder = os.path.abspath(os.path.join(path, '../../../../../../mask'))

os.makedirs(mask_folder, exist_ok=True)

finddir = [f for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))]

for f in finddir:
    file_path = os.path.join(path, f)

    
    dinfo = pydicom.dcmread(file_path)
    dread = dinfo.pixel_array

    lev = threshold_multiotsu(dread, classes=3)
    msk = np.digitize(dread, bins=lev)

    msk = (msk > 1).astype(np.uint16)  

    ds = dinfo.copy()
    ds.PixelData = msk.tobytes()
    ds.Rows, ds.Columns = msk.shape
    ds.SamplesPerPixel = 1
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.BitsAllocated = 16
    ds.BitsStored = 16
    ds.HighBit = 15
    ds.PixelRepresentation = 0

    output_path = os.path.join(mask_folder, f)
    pydicom.dcmwrite(output_path, ds)

print("Alle Masken gespeichert in:", mask_folder)
print("Öffne den Ordner in ImageJ oder einem DICOM-Viewer, um mit den Pfeiltasten durchzublättern.")
