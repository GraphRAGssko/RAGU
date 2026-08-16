import json
import os

ids = [
    "30740180-ffd2-4ce0-b0c0-e0dacf517bdd",
    "8c9c2e8a-0e3a-42a0-9123-4f6adea7e76c",
    "bcd76805-efd3-43fb-a424-d202b6ce5233",
    "c659dcfb-5dcd-4d69-9a78-8fe2a9edcc2c"
]

brain_dir = "/home/jeff3/.gemini/antigravity-ide/brain"
out_dir = "/home/jeff3/pro-antigravity/graphRAG/RAGU"

for cid in ids:
    transcript_path = os.path.join(brain_dir, cid, ".system_generated", "logs", "transcript.jsonl")
    out_path = os.path.join(out_dir, f"conversation_{cid}.md")
    
    if not os.path.exists(transcript_path):
        print(f"Skipping {cid}: transcript not found")
        continue
        
    print(f"Exporting {cid} to {out_path}")
    with open(transcript_path, "r", encoding="utf-8") as f_in, open(out_path, "w", encoding="utf-8") as f_out:
        f_out.write(f"# Conversation {cid}\n\n")
        for line in f_in:
            if not line.strip(): continue
            try:
                data = json.loads(line)
                step_type = data.get("type", "UNKNOWN")
                source = data.get("source", "UNKNOWN")
                content = data.get("content", "")
                
                # We only want to export actual dialogue/messages to keep the MD clean
                if step_type in ["USER_INPUT", "PLANNER_RESPONSE", "MESSAGE"] and content:
                    f_out.write(f"### {source} ({step_type})\n\n")
                    f_out.write(f"{content}\n\n")
                    f_out.write("---\n\n")
            except Exception as e:
                pass
