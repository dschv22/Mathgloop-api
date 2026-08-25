import sys
import os

# Add current directory to sys.path so we can import services
sys.path.append(os.getcwd())

from services.rule_engine import RuleEngine

engine = RuleEngine()
local_response = engine.ask("5+5")

if local_response:
    print("SUCCESS:", local_response.success)
    print("RESULT:", local_response.result)
    print("ERROR:", local_response.error)
else:
    print("No response from RuleEngine")
