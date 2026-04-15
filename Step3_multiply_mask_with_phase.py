import os
import pydicom
import numpy as np

phase_dir = r'C:\LSP\2024-2025\Magdeburg\Datenauswertung\Flussmessung\25_07_08-12_33_34-DST-1_3_12_2_1107_5_2_19_45007\scans\Q1p3_v8\maglow\flowdata\flow\25-BEAT_FQ_3D_1iso_fov256_v8_Q1p3_P\resources\DICOM\files'
mask_dir = r'C:\LSP\2024-2025\Magdeburg\Datenauswertung\Flussmessung\25_07_08-12_33_34-DST-1_3_12_2_1107_5_2_19_45007\scans\Q1p3_v8\maglow\mask'
output_dir = r'C:\LSP\2024-2025\Magdeburg\Datenauswertung\Flussmessung\25_07_08-12_33_34-DST-1_3_12_2_1107_5_2_19_45007\scans\Q1p3_v8\maglow\mult_mask_flow'


os.makedirs(output_dir, exist_ok=True)

phase_files = sorted(os.listdir(phase_dir))
mask_files = sorted(os.listdir(mask_dir))

num_masks = len(mask_files)
mcounter = 0  

for i, ph_file in enumerate(phase_files[2:], start=2):  
    phase_path = os.path.join(phase_dir, ph_file)
    phase_ds = pydicom.dcmread(phase_path)
    phase_pixels = phase_ds.pixel_array

    mask_file = mask_files[mcounter % num_masks]  
    mask_path = os.path.join(mask_dir, mask_file)
    mask_pixels = pydicom.dcmread(mask_path).pixel_array

    mult = phase_pixels * mask_pixels

    mult[mult == 0] = 2048

    mult = mult.astype(phase_pixels.dtype)

    phase_ds.PixelData = mult.tobytes()
    phase_ds.Rows, phase_ds.Columns = mult.shape
    phase_ds.BitsAllocated = mult.dtype.itemsize * 8
    phase_ds.BitsStored = phase_ds.BitsAllocated
    phase_ds.HighBit = phase_ds.BitsStored - 1

    output_path = os.path.join(output_dir, ph_file)
    pydicom.dcmwrite(output_path, phase_ds, write_like_original=True)

    mcounter += 1

print("Processing complete. Masked DICOMs saved in:", output_dir)
