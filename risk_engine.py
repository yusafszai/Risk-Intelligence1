"""
Risk Intelligence Engine — Core logic for Credit Risk Scoring and Portfolio Analytics.
Focused on Business Intelligence: Insight, Impact, and Recommendations.
"""
import os
import json
import pandas as pd
from tools import ds_tools, ml_tools

class RiskEngine:
    def __init__(self, llm_call_fn):
        self.llm = llm_call_fn

    def analyze_individual_risk(self, applicant_data):
        """Feature 1: Credit Risk Scoring."""
        prompt = f"""You are a Credit Risk Intelligence Agent. Analyze this loan application and provide a score (0-100) and decision.
    
APPLICANT DATA:
{json.dumps(applicant_data, indent=2)}

OUTPUT JSON FORMAT:
{{
  "score": "0-100",
  "decision": "Approve / Review / Reject",
  "explanation": "Why this score?",
  "factors": ["factor 1", "factor 2"],
  "business_impact": "Impact of this decision",
  "recommendation": "Next steps"
}}
"""
        response = self.llm(prompt)
        # Attempt to extract JSON
        try:
            return json.loads(response[response.find('{'):response.rfind('}')+1])
        except:
            return {"raw_response": response}

    def analyze_portfolio_risk(self, file_path):
        """Feature 2: Portfolio Risk Dashboard."""
        if not os.path.exists(file_path):
            return {"error": f"File {file_path} not found."}
            
        # Get basic stats from ds_tools
        ds_res = ds_tools.analyze_dataset(file_path)
        if not ds_res["success"]:
            return ds_res
            
        data_summary = ds_res["data"]
        
        prompt = f"""You are a Credit Risk Intelligence Platform. Analyze this portfolio summary and provide key strategic insights.
    
PORTFOLIO SUMMARY:
{json.dumps(data_summary, indent=2)}

FORMAT:
1. Executive Summary
2. High-Risk Clusters Detected
3. Portfolio Health Score
4. Recommended Actions for the Board
"""
        insights = self.llm(prompt)
        return {"summary": data_summary, "insights": insights}

    def detect_early_warnings(self, file_path):
        """Feature 3: Early Warning Signals."""
        # Simple heuristic + LLM discovery
        df = pd.read_csv(file_path)
        high_dti = df[df['DTI'] > 0.6].to_dict(orient='records')
        low_credit = df[df['Credit_Score_Internal'] < 550].to_dict(orient='records')
        
        prompt = f"""As a Risk Analyst, detect potential early warning signals in these flagged high-risk records.
Look for sudden risk increases or suspicious patterns.

FLAGGED RECORDS:
{json.dumps(high_dti[:10], indent=2)}

Provide a concise "Risk Alert" summary.
"""
        alerts = self.llm(prompt)
        return {"flags": {"high_dti_count": len(high_dti), "low_credit_count": len(low_credit)}, "alerts": alerts}
