import re

# Read the file
with open('telegram.py', 'r') as f:
    content = f.read()

# Replace the method signature
content = re.sub(
    r'time_remaining: str\) -> bool:',
    'time_remaining: str, earned_amount: str = None) -> bool:',
    content
)

# Replace the docstring
content = re.sub(
    r'"Send roll success notification."',
    '"Send enhanced roll success notification with earnings info."',
    content
)

# Replace the message content
old_message = '''        message = (
            f"🎉 <b>Roll #{roll_count} Successful!</b>\\\\n\\\\n"
            f"💰 <b>Balance:</b> {balance}\\\\n"
            f"⏰ <b>Next roll in:</b> {time_remaining}\\\\n"
            f"🕐 <b>Time:</b> {datetime.now().strftime('%H:%M:%S')}"
        )'''

new_message = '''        message = (
            f"🎉 <b>ROLL SUCCESS #{roll_count}</b>\\\\n\\\\n"
            f"💰 <b>Earned:</b> <code>+{earned_amount or 'Unknown'}</code>\\\\n"
            f"💼 <b>Total Balance:</b> <code>{balance}</code>\\\\n"
            f"⏰ <b>Next Roll:</b> {time_remaining}\\\\n"
            f"🕐 <b>Time:</b> {datetime.now().strftime('%H:%M:%S')}\\\\n"
            f"🤖 <b>Status:</b> ✅ Automated Success"
        )'''

content = content.replace(old_message, new_message)

# Write the file back
with open('telegram.py', 'w') as f:
    f.write(content)

print("✅ Telegram.py updated successfully")
