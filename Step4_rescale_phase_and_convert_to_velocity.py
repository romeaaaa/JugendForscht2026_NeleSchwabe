import os
import numpy as np
import pydicom
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
import vtk
from vtk.util import numpy_support

path = r"C:\LSP\2025-2026\Magdeburg\Datenauswertung\Flussmessung\25_07_08-12_33_34-DST-1_3_12_2_1107_5_2_19_45007\scans\Q1p3_v8\maglow\mult_mask_flow"
output_path = r"C:\LSP\2025-2026\Magdeburg\Datenauswertung\Flussmessung\25_07_08-12_33_34-DST-1_3_12_2_1107_5_2_19_45007\scans\Q1p3_v8"

venc = 8  # cm/s


files = [f for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))]
files.sort()

if len(files) == 0:
    raise FileNotFoundError(f"Keine DICOM-Dateien im Pfad gefunden: {path}")

num_files = len(files)
print(f"Gefundene Dateien: {num_files}")


vel = np.zeros((256, 104, num_files))


for i, f in enumerate(files):
    full_path = os.path.join(path, f)
    dicom_data = pydicom.dcmread(full_path)
    img = dicom_data.pixel_array.astype(float)
    
    
    phi_pi = ((img * 2) - 4096) * (np.pi / 4096)
    
    
    vel[:, :, i] = venc * (phi_pi / np.pi)


num_slices = num_files // 3
vy = vel[:, :, 0:num_slices]
vz = vel[:, :, num_slices:2*num_slices]
vx = vel[:, :, 2*num_slices:3*num_slices]


cut_start = 8   
cut_end   = 8   

vx = vx[:, :, cut_start:-cut_end]
vy = vy[:, :, cut_start:-cut_end]
vz = vz[:, :, cut_start:-cut_end]

print(f"Remaining slices after cropping: {vx.shape[2]}")



np.save(os.path.join(output_path, 'vy.npy'), vy)
np.save(os.path.join(output_path, 'vz.npy'), vz)
np.save(os.path.join(output_path, 'vx.npy'), vx)


v_abs = np.sqrt(vy**2 + vz**2 + vx**2)
np.save(os.path.join(output_path, 'v_abs.npy'), v_abs)




Nx, Ny, Nz = vx.shape
vtk_file = os.path.join(output_path, "velocity1.vti")


imageData = vtk.vtkImageData()
imageData.SetDimensions(Nx, Ny, Nz)
px_spacing = dicom_data.PixelSpacing
slice_thickness = dicom_data.SliceThickness

imageData.SetSpacing(
    float(px_spacing[1]),
    float(px_spacing[0]),
    float(slice_thickness)
)
imageData.SetOrigin(0.0, 0.0, 0.0)



velocity = np.stack((vx, vy, vz), axis=-1).reshape(-1, 3, order="F")
vtk_velocity = numpy_support.numpy_to_vtk(num_array=velocity, deep=True, array_type=vtk.VTK_FLOAT)
vtk_velocity.SetName("Velocity")
imageData.GetPointData().SetVectors(vtk_velocity)


v_abs_flat = v_abs.flatten(order="F")
vtk_vabs = numpy_support.numpy_to_vtk(num_array=v_abs_flat, deep=True, array_type=vtk.VTK_FLOAT)
vtk_vabs.SetName("v_abs")
imageData.GetPointData().AddArray(vtk_vabs)


writer = vtk.vtkXMLImageDataWriter()
writer.SetFileName(vtk_file)
writer.SetInputData(imageData)
writer.Write()
print(f"VTK-Datei für ParaView gespeichert: {vtk_file}")




