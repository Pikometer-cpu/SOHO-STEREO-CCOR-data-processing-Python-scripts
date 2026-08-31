import matplotlib
matplotlib.use('Agg')  # Keeps backend safe just in case

# Required imports
import os
from astropy.io import fits
import cv2
import glob
import numpy as np

# ---------------- 1. SETUP PATHS & PARAMETERS ----------------
BASE_DIR = r"Disk:\Folder\Folder\...." # ----------------------------------------------------------------------------- CHANGE THIS!!
GAMMA = 0.8 # Set gamma value (< 1.0 brightens faint details, > 1.0 increases contrast)

# --- SHARPENING PARAMETERS ---
# Higher values increase sharpness. 0.0 turns it off. Try 0.5 to 1.5 for coronagraphs.
SHARPEN_AMOUNT = 0.8  

def process_folder():
    folder_input = input("\nEnter folder name: ").strip().strip('"')
    if folder_input.lower() == 'q': return

    # Input directory: YOURCCOR2FOLDER/images/foldername
    input_dir = os.path.join(BASE_DIR, "FOLDER FOR FITS", folder_input)  # ----------------------------------------------------------------------------- CHANGE THIS!!
    
    # Output directory: YOURCCOR2FOLDER/processed/foldername
    output_dir = os.path.join(BASE_DIR, "FOLDER FOR PROCESSED", folder_input)  # ----------------------------------------------------------------------------- CHANGE THIS!!
    os.makedirs(output_dir, exist_ok=True) 

    # Get organized list of files
    file_list = sorted(glob.glob(os.path.join(input_dir, '*.fits'))) 
    nf = len(file_list)                                             

    if nf == 0:
        return print(f"No FITS files found in path: {input_dir}")

    # ---------------- 2. BUILD DATA CUBE & MEDIAN BACKGROUND ----------------
    print(f"Loading {nf} files into data cube")
    data_cube = np.empty((1920, 2048, nf))                  
    for idx, each_file in enumerate(file_list):             
        img, hdr = fits.getdata(each_file, header=True)     
        # Clean NaNs upon initial load so they don't break downstream math
        data_cube[:, :, idx] = np.nan_to_num(img, nan=0.0, posinf=0.0, neginf=0.0) * 1e12                   
        
    print("Calculating median background")
    med_img = np.median(data_cube, axis=2)                  
    med_img[med_img <= 0] = np.nan  # Prevent division by zero anomalies

    # ---------------- 3. COMPUTE GLOBAL SCALING LIMITS ----------------
    print("Computing stable global scale thresholds via division ratios")
    sample_stack = []
    for idx in range(min(20, nf)):
        # Switch to Division ratio for the sample check
        div_frame = data_cube[:, :, idx] / med_img
        sample_stack.append(div_frame)

    # Clean up the sample stack for safe percentile tracking
    sample_stack = np.nan_to_num(sample_stack, nan=1.0, posinf=2.0, neginf=0.0)

    # Updated to strict limits
    GLOBAL_LO = np.percentile(sample_stack, 3.0)
    GLOBAL_HI = np.percentile(sample_stack, 99.82)

    if GLOBAL_HI <= GLOBAL_LO: GLOBAL_HI = GLOBAL_LO + 0.1

    # ---------------- 4. LOOP THROUGH EVERY IMAGE AND PROCESS/SAVE ----------------
    print(f"Processing images")
    for idx, each_file in enumerate(file_list):
        # Extract the original file name to reuse it for the output PNG
        base_name = os.path.basename(each_file)
        out_name = os.path.splitext(base_name)[0] + ".png"
        out_path = os.path.join(output_dir, out_name)
        
        # Core Division Pipeline Stage
        processed_img = data_cube[:, :, idx] / med_img                 
        processed_img = np.nan_to_num(processed_img, nan=1.0, posinf=GLOBAL_HI, neginf=GLOBAL_LO)

        # Map the data using the fixed GLOBAL limits
        normalized = (processed_img - GLOBAL_LO) / (GLOBAL_HI - GLOBAL_LO)
        clipped = np.clip(normalized, 0, 1)

        # --- GAMMA SCALING STAGE ---
        gamma_scaled = np.power(clipped, GAMMA)
        
        # --- FLIP MATRIX STAGE (Vertical + Horizontal matching original script) ---
        flipped = np.flipud(np.fliplr(gamma_scaled)) 
        flipped = np.fliplr(flipped)            
        
        # Double check and wipe out any stray math anomalies before typecasting
        clean_flipped = np.nan_to_num(flipped, nan=0.0, posinf=1.0, neginf=0.0)
        
        # Convert to standard 8-bit grayscale array securely
        output_pixels = (clean_flipped * 255).astype(np.uint8)
        
        # --- SHARPENING STAGE (Unsharp Mask) ---
        if SHARPEN_AMOUNT > 0:
            # Gaussian blur isolates low-frequency background structures
            blurred = cv2.GaussianBlur(output_pixels, (5, 5), 0)
            # addWeighted subtracts the blur to boost high-frequency fine details (like CMEs)
            sharpened = cv2.addWeighted(output_pixels, 1.0 + SHARPEN_AMOUNT, blurred, -SHARPEN_AMOUNT, 0)
            # Clip values securely to stay within valid 8-bit grayscale bounds
            output_pixels = np.clip(sharpened, 0, 255).astype(np.uint8)
        
        # Save directly via OpenCV to preserve pixel-perfection
        cv2.imwrite(out_path, output_pixels)
        
        print(f"Saved: {out_name}")

    print("Done")

if __name__ == "__main__":
    process_folder()
