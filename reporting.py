from pathlib import Path


# Save simulated outreach drafts / overwrite each run
def save_outreach_messages(messages):
    output = Path("output")
    output.mkdir(exist_ok=True)
    filename = output / "outreach_messages.txt"

    with open(filename, "w", encoding="utf-8") as file:
        file.write("SIMULATED OUTREACH - SYNTHETIC STUDENT DATA\n")
        file.write("Drafts for human review only. No messages sent.\n")
        file.write(f"Total drafts: {len(messages)}\n")

        for message in messages:
            file.write("\n" + "-" * 60 + "\n\n")
            file.write(message + "\n")

    return filename
