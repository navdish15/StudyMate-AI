from summary_generator import summarize_text


sample_text = """
Cybercrime is also called computer crime. It involves using
computers and the internet to perform illegal activities.

Examples of cybercrime include email fraud, identity theft,
theft of financial information, hacking and cyber extortion.

Cybercriminals may attack computer systems using viruses
and malware. They may also use computers to commit other crimes.

Cybersecurity helps protect computer systems, networks
and personal information from cyber attacks.
"""

print("Starting Summary Generator Test...\n")

result = summarize_text(sample_text)

print("SUMMARY:")
print(result["summary"])

print("\nKEY POINTS:")

for index, point in enumerate(result["key_points"], start=1):
    print(f"{index}. {point}")

print("\nSummary Generator Test Completed!")