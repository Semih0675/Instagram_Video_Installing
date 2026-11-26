#!/bin/bash
cd "$(dirname "$0")"
python3 insta_indirici.py || {
    echo
    echo "Uygulama başlatılamadı. Python kurulu mu? https://www.python.org/downloads/"
    read -n 1 -s -r -p "Kapatmak için bir tuşa bas..."
}
