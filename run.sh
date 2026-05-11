#!/bin/bash

cd Scripts || exit

if [ ! -d "venv" ]; then
    echo "Creating venv..."
    python3 -m venv venv > /dev/null 2>&1
fi

echo "Installing packages, please wait..."

source venv/bin/activate && python3 -m pip install -r requirements.txt > /dev/null 2>&1

echo "Ready!"

python3 main.py

read -p "Press [Enter] key to continue..."