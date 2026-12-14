#!/bin/bash
echo "Installing game dependencies..."
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
echo "Done. Run ./run.sh to play."
