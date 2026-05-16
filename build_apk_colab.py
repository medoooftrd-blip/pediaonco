"""
PédiaOnco APK Builder — Google Colab Notebook
==============================================
Copy the sections below into separate Colab cells.

Step 1: Connect to Google Drive and upload the project
Step 2: Install Buildozer dependencies
Step 3: Build the APK
Step 4: Download the APK

Before starting:
  1. Archive the project:
     cd /Users/mac/Desktop && tar czf PédiaOnco.tar.gz PédiaOnco
     (excludes __pycache__ and .DS_Store automatically)
  2. Upload PédiaOnco.tar.gz to your Google Drive

Then open https://colab.research.google.com and paste the cells below.
"""

# ═══════════════════════════════════════════════════════════════
# CELL 1 — Mount Google Drive & extract project
# ═══════════════════════════════════════════════════════════════
"""
from google.colab import drive
import os

drive.mount("/content/drive")

# Replace FILE_ID with your file's ID from the Drive sharing link
# (the long string between /d/ and /view)
FILE_ID = "17ADqW5ATQlpRF0_zvQfJDkvILFzbPtbq"

# Download directly from Drive using file ID
!pip install -q gdown
!gdown --id {FILE_ID} -O /content/PédiaOnco.tar.gz

# Extract
!tar xzf /content/PédiaOnco.tar.gz -C /content/
print("Extracted to /content/PédiaOnco/")
!ls /content/PédiaOnco/
"""

# ═══════════════════════════════════════════════════════════════
# CELL 2 — Install Buildozer & dependencies
# ═══════════════════════════════════════════════════════════════
"""
# Update system packages
!apt-get update -qq
!apt-get install -y -qq git zip unzip openjdk-17-jdk python3-pip autoconf libtool \
    pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev \
    libssl-dev libltdl-dev 2>&1 | tail -5

# Install Cython & Buildozer
!pip install -q cython buildozer 2>&1 | tail -3

# Verify
!buildozer --version
!java -version 2>&1 | head -1
"""

# ═══════════════════════════════════════════════════════════════
# CELL 3 — Build the APK (takes 15-30 minutes)
# ═══════════════════════════════════════════════════════════════
"""
%cd /content/PédiaOnco

# Initialize Buildozer (creates default .buildozer dir)
!buildozer init

# Copy our existing buildozer.spec (already in project root)
!cat buildozer.spec | head -5

# Build debug APK
!buildozer -v android debug 2>&1
"""

# ═══════════════════════════════════════════════════════════════
# CELL 4 — Download the APK
# ═══════════════════════════════════════════════════════════════
"""
from google.colab import files
import glob

apk = glob.glob("/content/PédiaOnco/bin/*.apk")
if apk:
    print(f"APK found: {apk[0]}")
    files.download(apk[0])
else:
    print("No APK found in bin/ — check build output for errors")
"""

# ═══════════════════════════════════════════════════════════════
# ALTERNATIVE: Build with python-for-android (p4a) directly
# Use this if buildozer has issues
# ═══════════════════════════════════════════════════════════════
"""
# Only use this if the buildozer approach fails
!pip install -q python-for-android 2>&1 | tail -3

%cd /content/PédiaOnco

!p4a apk --private . --name "PédiaOnco" \
    --package "com.pediaonco.app" \
    --version "1.0" \
    --bootstrap sdl2 \
    --requirements "python3,kivy==2.3.1,Pillow" \
    --source android/main_android.py \
    --icon assets/icons/icon_raw.png \
    --presplash assets/icons/icon_raw.png \
    --orientation portrait \
    --arch arm64-v8a \
    --permission INTERNET \
    --debug 2>&1
"""

if __name__ == "__main__":
    print(__doc__)
