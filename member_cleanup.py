"""
Member Cleanup Script
Author: [Your Name]
Date: February 11, 2026

This script cleans messy signup data from multiple landing pages.
"""

import pandas as pd
from datetime import datetime
import re

def parse_date(date_str):
    """
    Convert various date formats to YYYY-MM-DD
    Handles: YYYY-MM-DD, MM/DD/YY, DD/MM/YY, and text like "Yesterday"
    """
    if pd.isna(date_str) or not date_str:
        return None
    
    date_str = str(date_str).strip()
    
    # Handle text dates like "Yesterday", "Today"
    if date_str.lower() in ['yesterday', 'today', 'now']:
        return None  # Mark as invalid
    
    # Try different formats
    formats = [
        '%Y-%m-%d',      # 2023-01-15
        '%m/%d/%y',      # 02/12/23
        '%d/%m/%y',      # 12/02/23
        '%Y/%m/%d',      # 2023/01/15
        '%m-%d-%Y',      # 01-15-2023
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).strftime('%Y-%m-%d')
        except:
            continue
    
    return None  # If nothing works


def is_garbage_data(row):
    """
    Identify test/garbage data based on multiple signals
    Returns True if data should be quarantined
    """
    email = str(row.get('email', '')).lower()
    name = str(row.get('name', '')).lower()
    notes = str(row.get('notes', '')).lower()
    
    # Check for test emails
    if 'test' in email or email.endswith('test.com'):
        return True
    
    # Check for ignore keywords in notes
    if 'ignore' in notes or 'test' in notes.lower():
        return True
    
    # Check for single-word names (likely incomplete)
    if len(name.split()) < 2 and name != 'nan':
        return True
    
    # Check for numbers in name (J4ne)
    if re.search(r'\d', name):
        return True
    
    # Check for invalid dates
    if pd.isna(row.get('signup_date_clean')) or row.get('signup_date_clean') is None:
        return True
    
    return False


def normalize_email(email):
    """
    Normalize email for deduplication
    Removes dots and plus-aliases from Gmail addresses
    """
    email = str(email).lower().strip()
    
    if '@gmail.com' in email:
        local_part = email.split('@')[0]
        # Remove dots and everything after +
        local_part = local_part.replace('.', '')
        if '+' in local_part:
            local_part = local_part.split('+')[0]
        return f"{local_part}@gmail.com"
    
    return email


def main():
    print("🚀 Starting Member Cleanup Script...\n")
    
    # Read the CSV - entire rows are wrapped in quotes as single fields
    import csv
    
    data_rows = []
    with open('/mnt/user-data/uploads/signup.csv', 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            # Each row is a single quoted string, split by comma
            if row and row[0]:
                # Split the string by comma, handling the trailing comma
                parts = row[0].split(',')
                # Handle empty notes field (trailing comma)
                if len(parts) < 5:
                    parts.append('')
                data_rows.append(parts[:5])  # Take only first 5 parts
    
    # First row is header
    header = data_rows[0]
    data = data_rows[1:]
    
    df = pd.DataFrame(data, columns=header)
    print(f"📊 Loaded {len(df)} total records")
    
    # Step 1: Standardize dates
    print("\n1️⃣ Standardizing dates...")
    df['signup_date_clean'] = df['signup_date'].apply(parse_date)
    
    # Step 2: Normalize emails for deduplication
    print("2️⃣ Normalizing emails...")
    df['email_normalized'] = df['email'].apply(normalize_email)
    
    # Step 3: Identify garbage data
    print("3️⃣ Identifying low-quality leads...")
    df['is_garbage'] = df.apply(is_garbage_data, axis=1)
    
    # Separate quarantine data
    quarantine_df = df[df['is_garbage']].copy()
    clean_df = df[~df['is_garbage']].copy()
    
    print(f"   ⚠️  Quarantined: {len(quarantine_df)} records")
    print(f"   ✅ Clean: {len(clean_df)} records")
    
    # Step 4: Handle multi-plan users
    print("4️⃣ Handling duplicates and multi-plan users...")
    
    # Group by normalized email
    final_records = []
    
    for email, group in clean_df.groupby('email_normalized'):
        if len(group) > 1:
            # Multi-plan or duplicate user
            # Sort by date to get most recent
            group = group.sort_values('signup_date_clean', ascending=False)
            
            # Check if they signed up for different plans
            unique_plans = group['plan'].unique()
            is_multi_plan = len(unique_plans) > 1
            
            # Keep the most recent record
            latest = group.iloc[0].copy()
            latest['is_multi_plan'] = is_multi_plan
            final_records.append(latest)
        else:
            # Single signup
            record = group.iloc[0].copy()
            record['is_multi_plan'] = False
            final_records.append(record)
    
    # Create final dataframe
    final_df = pd.DataFrame(final_records)
    
    # Step 5: Select and order columns for output
    output_columns = ['name', 'email', 'signup_date_clean', 'plan', 'is_multi_plan', 'notes']
    final_output = final_df[output_columns].copy()
    final_output.rename(columns={'signup_date_clean': 'signup_date'}, inplace=True)
    
    # Sort by signup date
    final_output = final_output.sort_values('signup_date', ascending=False)
    
    # Save files
    print("\n5️⃣ Saving cleaned files...")
    final_output.to_csv('/mnt/user-data/outputs/members_final.csv', index=False)
    quarantine_df[['name', 'email', 'signup_date', 'plan', 'notes']].to_csv(
        '/mnt/user-data/outputs/quarantine.csv', index=False
    )
    
    print(f"\n✨ Done!")
    print(f"   📁 Final members: {len(final_output)} records → members_final.csv")
    print(f"   🗑️  Quarantined: {len(quarantine_df)} records → quarantine.csv")
    print(f"   📉 Removed: {(len(quarantine_df) / len(df) * 100):.1f}% of original data")
    
    # Summary statistics
    print("\n📊 Summary:")
    print(f"   - Multi-plan users: {final_output['is_multi_plan'].sum()}")
    print(f"   - Plan A: {(final_output['plan'] == 'Plan A').sum()}")
    print(f"   - Plan B: {(final_output['plan'] == 'Plan B').sum()}")
    print(f"   - Plan C: {(final_output['plan'] == 'Plan C').sum()}")


if __name__ == "__main__":
    main()
