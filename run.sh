#!/data/data/com.termux/files/usr/bin/bash
# Termux va oddiy Linux uchun ishga tushirish skripti

if [ -d "venv" ]; then
    source venv/bin/activate
fi

python main.py
