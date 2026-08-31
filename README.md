# SOHO-STEREO-CCOR-data-processing-Python-scripts
This is a GitHub repository hosting Python codes that can be used to process images from SOHO/LASCO, STEREO/SECCHI and CCOR-1/-2 coronographs. Here, for example. you can find a script that allows you to perform median background subtraction from image.

#-----GUIDE TO PREPARING-----#

To use these scripts, first, create a main folder with two subfolders: one for FITS images and another one for processed PNGs.
Put the script file in main folder, but not in any of the subfolders. Something like:

-Processed images
-FITS images
-script.py

Before you use the script yet, open it and find the line that requires you to write your main folder location (something like (disk):\folder\folder\....) and each of subfolders.
Check required imports.

#--- HOW TO USE ---#

To use the script, first you have to create a subfolder within folder for FITS (mainfolder\folder for FITS\date).
Next, open Powershell and type cd and after that, your path to mainfolder surrounded by symbol '
So, for example if your main folder location is C:\Users\John\mainfolder,
type:

cd 'C:\Users\John\mainfolder'

After that, type in 

python (scriptname)

You will be asked which folder within FITS folder to process.

Your png images will be saved in mainfolder\folder for processed\date.

For viewing the PNGs, I recommend XnView and GIMP but feel free to use any other program.

            
