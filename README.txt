MEMBER CLEANUP SCRIPT - SUBMISSION
===================================

Author: ROHIT KUMAR
Date: February 11, 2026
Assignment: Member Cleanup Script


HOW TO RUN THE SCRIPT:
======================

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Place your signups.csv file in the same directory

3. Run the script:
   ```
   python member_cleanup.py
   ```

4. Check the outputs:
   - members_final.csv (clean data for CRM)
   - quarantine.csv (removed data for manual review)


FILES INCLUDED:
===============

1. member_cleanup.py - Main Python script
2. requirements.txt - Required libraries
3. ANSWERS.txt - Answers to the two questions
4. members_final.csv - Cleaned output (4 records)
5. quarantine.csv - Quarantined records (4 records)
6. README.txt - This file


WHAT THE SCRIPT DOES:
=====================

✅ Standardizes all dates to YYYY-MM-DD format
✅ Identifies and removes duplicate entries
✅ Flags test/garbage data and moves to quarantine
✅ Handles multi-plan users (keeps latest + adds flag)
✅ Normalizes emails to catch Gmail aliases
✅ Generates clean CRM-ready output


RESULTS:
========

Original records: 8
Clean records: 4 (50%)
Quarantined: 4 (50%)
Multi-plan users: 0

The high removal rate (50%) is due to:
- Test accounts (test@test.com)
- Duplicate entries (John Doe appeared 3 times)
- Invalid dates ("Yesterday")
- Incomplete data (single names like "Bob")
- Typos in names ("J4ne")


NOTES:
======

- All quarantined data is preserved for manual review
- Script is defensive and thorough about data quality
- Gmail email normalization catches plus-aliases and dots
- Multi-plan detection ready for future data
