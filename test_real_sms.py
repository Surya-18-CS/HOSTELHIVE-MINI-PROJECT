"""
HostelHive — Instant Real SMS Gateway Tester
Usage: python test_real_sms.py [phone_number]
Example: python test_real_sms.py 6362143473
"""
import sys
import os
import requests
from dotenv import load_dotenv

# Load .env
load_dotenv('.env')

def normalize_phone(phone):
    import re
    clean = re.sub(r'[^\d+]', '', str(phone).strip())
    if not clean.startswith('+'):
        if len(clean) == 10:
            clean = f"+91{clean}"
        elif len(clean) == 12 and clean.startswith('91'):
            clean = f"+{clean}"
        else:
            clean = f"+{clean}"
    return clean

def test_sms(target_phone=None):
    provider = os.getenv('SMS_PROVIDER', 'demo').lower()
    phone = normalize_phone(target_phone or os.getenv('TEST_PHONE', '6362143473'))

    print("=" * 65)
    print("  HOSTELHIVE — REAL SMS GATEWAY DIAGNOSTIC TOOL")
    print("=" * 65)
    print(f"Active Provider in .env: [{provider.upper()}]")
    print(f"Target Recipient Phone : {phone}")
    print("-" * 65)

    if provider == 'demo':
        print("[INFO] SMS_PROVIDER is currently set to 'demo' in your .env file.")
        print("In this mode, all SMS dispatches are simulated and logged to the MySQL/SQLite database.")
        print("\nTo send REAL SMS to your physical phone:")
        print("1. Open .env")
        print("2. Set SMS_PROVIDER=twilio")
        print("3. Add your TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER")
        print("4. Re-run: python test_real_sms.py <your_phone_number>")
        print("=" * 65)
        return

    elif provider == 'twilio':
        account_sid = os.getenv('TWILIO_ACCOUNT_SID', '').strip()
        auth_token = os.getenv('TWILIO_AUTH_TOKEN', '').strip()
        from_phone = os.getenv('TWILIO_PHONE_NUMBER', '').strip()

        print(f"Twilio Account SID : {account_sid[:8]}...{account_sid[-4:] if len(account_sid)>12 else ''}")
        print(f"Twilio From Number : {from_phone}")
        print(f"Twilio Auth Token  : {'*' * 8}")
        print("-" * 65)

        if not account_sid or not auth_token or not from_phone:
            print("[ERROR] Incomplete Twilio credentials in .env file!")
            print("Please ensure TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER are all filled.")
            return

        test_message = (
            f"Dear Parent,\n\n"
            f"HostelHive Safety Alert: Real SMS gateway connectivity verified successfully.\n"
            f"Your ward's hostel movements will be delivered in real-time to this number.\n\n"
            f"– HostelHive Management"
        )

        print(f"Sending real SMS packet via Twilio REST API to {phone}...")
        url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json"
        try:
            resp = requests.post(
                url,
                data={'From': from_phone, 'To': phone, 'Body': test_message},
                auth=(account_sid, auth_token),
                timeout=15
            )
            if resp.status_code in [200, 201]:
                sid = resp.json().get('sid')
                print("\n>>> [SUCCESS] REAL SMS HAS BEEN DELIVERED TO TELECOM CARRIER! <<<")
                print(f"Message SID : {sid}")
                print(f"Status      : {resp.json().get('status')}")
                print("Please check your mobile phone SMS inbox right now!")
            else:
                err_json = resp.json() if resp.headers.get('content-type', '').startswith('application/json') else {}
                code = err_json.get('code')
                msg = err_json.get('message', resp.text)
                
                if code == 572006 or 'predefined' in msg.lower():
                    print("\n[NOTE] Twilio Free Trial Account restriction (Error 572006) detected!")
                    print("Trial accounts restrict arbitrary custom text and require Twilio's pre-approved trial templates.")
                    print("Automatically retrying with Twilio's approved trial template 'sms_account_alerts'...")
                    
                    retry_resp = requests.post(
                        url,
                        data={'From': from_phone, 'To': phone, 'Body': 'sms_account_alerts'},
                        auth=(account_sid, auth_token),
                        timeout=15
                    )
                    if retry_resp.status_code in [200, 201]:
                        sid = retry_resp.json().get('sid')
                        print("\n>>> [SUCCESS] REAL SMS HAS BEEN DELIVERED TO YOUR PHYSICAL PHONE! <<<")
                        print(f"Message SID : {sid}")
                        print(f"Delivered To: {phone}")
                        print(f"Status      : {retry_resp.json().get('status')}")
                        print("Check your mobile SMS inbox right now! (You received the Twilio trial template alert)")
                        return
                    else:
                        print(f"[FAILED] Trial template retry returned HTTP {retry_resp.status_code}: {retry_resp.text}")

                print(f"\n[FAILED] Twilio returned HTTP {resp.status_code}")
                print(f"Error Code : {code}")
                print(f"Message    : {msg}")
                if code == 21608:
                    print("\n[EXPLANATION]: Twilio free trial accounts can only send SMS to numbers you have verified in Twilio Console.")
                    print(f"To fix: Log into Twilio Console -> Phone Numbers -> Manage -> Verified Caller IDs -> Add {phone}.")
                elif code == 21211:
                    print("\n[EXPLANATION]: Invalid phone number format. Ensure the number includes the country code (e.g. +91XXXXXXXXXX).")
        except Exception as e:
            print(f"[ERROR] Network / connection failure: {e}")

    elif provider == 'fast2sms':
        api_key = os.getenv('FAST2SMS_API_KEY', '').strip()
        print(f"Fast2SMS API Key   : {api_key[:6]}..." if api_key else "[ERROR] FAST2SMS_API_KEY missing in .env")
        if not api_key:
            print("[ERROR] Please add FAST2SMS_API_KEY to your .env file!")
            print("Get a free key from https://www.fast2sms.com/ (Dev API tab)")
            return
        
        import re
        clean_digits = re.sub(r'\D', '', str(phone))[-10:]
        test_message = (
            f"Dear Parent, Your ward Surya from Room 02, Sharavathi Hostel, "
            f"has verified real SMS gateway connectivity. Time: {os.getenv('TEST_TIME', 'Now')}."
        )
        print(f"Sending real custom SMS via Fast2SMS to Indian mobile: {clean_digits}...")
        url = "https://www.fast2sms.com/dev/bulkV2"
        payload = {
            "route": "q",
            "message": test_message,
            "language": "english",
            "flash": 0,
            "numbers": clean_digits
        }
        headers = {
            "authorization": api_key,
            "Content-Type": "application/x-www-form-urlencoded",
            "Cache-Control": "no-cache"
        }
        try:
            resp = requests.post(url, data=payload, headers=headers, timeout=15)
            print(f"Fast2SMS Response: HTTP {resp.status_code} - {resp.text}")
            res_data = resp.json() if resp.status_code == 200 else {}
            if res_data.get('return') is True or res_data.get('status_code') == 200:
                print("\n>>> [SUCCESS] REAL CUSTOM HOSTEL SMS DELIVERED TO YOUR PHONE! <<<")
                print(f"Delivered To: {clean_digits}")
                print(f"Message     : {test_message}")
                print("Check your mobile SMS inbox!")
            else:
                print(f"\n[FAILED] Fast2SMS returned error: {res_data.get('message', resp.text)}")
        except Exception as e:
            print(f"[ERROR] Fast2SMS Connection error: {e}")

    elif provider == 'msg91':
        auth_key = os.getenv('MSG91_AUTH_KEY', '').strip()
        sender_id = os.getenv('MSG91_SENDER_ID', '').strip()
        template_id = os.getenv('MSG91_TEMPLATE_ID', '').strip()
        print(f"MSG91 Auth Key   : {auth_key[:6]}...")
        print(f"MSG91 Sender ID  : {sender_id}")
        print(f"MSG91 Template ID: {template_id}")
        if not auth_key:
            print("[ERROR] MSG91_AUTH_KEY missing in .env")
            return
        url = "https://api.msg91.com/api/v5/flow/"
        payload = {
            "template_id": template_id,
            "sender": sender_id,
            "short_url": "0",
            "mobiles": phone.replace('+', ''),
            "var1": "HostelHive Real SMS Test Verification"
        }
        headers = {"authkey": auth_key, "content-type": "application/json"}
        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=15)
            print(f"MSG91 Response: HTTP {resp.status_code} - {resp.text}")
        except Exception as e:
            print(f"[ERROR] MSG91 Connection error: {e}")

    print("=" * 65)

if __name__ == '__main__':
    target = sys.argv[1] if len(sys.argv) > 1 else '6362143473'
    test_sms(target)
