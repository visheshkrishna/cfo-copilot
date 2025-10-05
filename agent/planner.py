import google.generativeai as genai
import os
from dotenv import load_dotenv
import json
from agent.tools import (
    get_revenue_vs_budget,
    get_gross_margin_trend,
    get_opex_breakdown,
    get_ebitda,
    get_cash_runway
)

# Load environment
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Define function declarations for Gemini
tools = [
    genai.protos.Tool(
        function_declarations=[
            genai.protos.FunctionDeclaration(
                name="get_revenue_vs_budget",
                description="Get revenue actual vs budget for a specific month in USD. Returns actual, budget, variance, and variance percentage.",
                parameters=genai.protos.Schema(
                    type=genai.protos.Type.OBJECT,
                    properties={
                        'month': genai.protos.Schema(
                            type=genai.protos.Type.STRING,
                            description="Month in YYYY-MM format (e.g., '2025-06' for June 2025)"
                        ),
                    },
                    required=['month']
                )
            ),
            genai.protos.FunctionDeclaration(
                name="get_gross_margin_trend",
                description="Get gross margin percentage trend for the last N months. Returns monthly gross margin %, revenue, and COGS.",
                parameters=genai.protos.Schema(
                    type=genai.protos.Type.OBJECT,
                    properties={
                        'num_months': genai.protos.Schema(
                            type=genai.protos.Type.INTEGER,
                            description="Number of recent months to show (default: 3)"
                        ),
                    },
                    required=[]
                )
            ),
            genai.protos.FunctionDeclaration(
                name="get_opex_breakdown",
                description="Get operating expense (Opex) breakdown by category (Marketing, Sales, R&D, Admin) for a specific month in USD.",
                parameters=genai.protos.Schema(
                    type=genai.protos.Type.OBJECT,
                    properties={
                        'month': genai.protos.Schema(
                            type=genai.protos.Type.STRING,
                            description="Month in YYYY-MM format (e.g., '2025-06' for June 2025)"
                        ),
                    },
                    required=['month']
                )
            ),
            genai.protos.FunctionDeclaration(
                name="get_ebitda",
                description="Calculate EBITDA (Revenue - COGS - Opex) for a specific month. Returns revenue, COGS, opex, EBITDA amount and margin %.",
                parameters=genai.protos.Schema(
                    type=genai.protos.Type.OBJECT,
                    properties={
                        'month': genai.protos.Schema(
                            type=genai.protos.Type.STRING,
                            description="Month in YYYY-MM format (e.g., '2025-06' for June 2025)"
                        ),
                    },
                    required=['month']
                )
            ),
            genai.protos.FunctionDeclaration(
                name="get_cash_runway",
                description="Calculate cash runway based on current cash balance and average monthly burn rate (last 3 months). Returns current cash, monthly burn, and runway in months.",
                parameters=genai.protos.Schema(
                    type=genai.protos.Type.OBJECT,
                    properties={},
                    required=[]
                )
            )
        ]
    )
]

# Map function names to actual functions
function_map = {
    "get_revenue_vs_budget": get_revenue_vs_budget,
    "get_gross_margin_trend": get_gross_margin_trend,
    "get_opex_breakdown": get_opex_breakdown,
    "get_ebitda": get_ebitda,
    "get_cash_runway": get_cash_runway
}

def process_query(user_question):
    """
    Process a user's CFO question using Gemini function calling.
    Returns: (text_response, data_for_chart, chart_type)
    """
    
    try:
        # Initialize model with function calling
        model = genai.GenerativeModel(
            'models/gemini-2.0-flash',
            tools=tools
        )
        
        # Start conversation
        chat = model.start_chat()
        
        # Send user question
        response = chat.send_message(user_question)
        
        # Check if model wants to call a function
        if response.candidates[0].content.parts[0].function_call:
            function_call = response.candidates[0].content.parts[0].function_call
            function_name = function_call.name
            function_args = dict(function_call.args)
            
            print(f"📞 Calling function: {function_name} with args: {function_args}")
            
            # Call the actual function
            if function_name in function_map:
                result = function_map[function_name](**function_args)
                
                print(f"📊 Function result: {result}")
                
                # Send function result back to Gemini for natural language response
                response = chat.send_message(
                    genai.protos.Content(
                        parts=[genai.protos.Part(
                            function_response=genai.protos.FunctionResponse(
                                name=function_name,
                                response={'result': result}
                            )
                        )]
                    )
                )
                
                # Extract text response
                text_response = response.text
                
                # Determine chart type and data based on function
                chart_type, chart_data = determine_chart(function_name, result)
                
                return text_response, chart_data, chart_type
            else:
                return f"Function {function_name} not found.", None, None
        else:
            # No function call - just return text
            return response.text, None, None
            
    except Exception as e:
        print(f"❌ Error in process_query: {str(e)}")
        import traceback
        traceback.print_exc()
        raise e

def determine_chart(function_name, data):
    """
    Determine what type of chart to show based on the function called.
    Returns: (chart_type, data)
    """
    
    if function_name == "get_revenue_vs_budget":
        return "bar", data
    
    elif function_name == "get_gross_margin_trend":
        return "line", data
    
    elif function_name == "get_opex_breakdown":
        return "pie", data
    
    elif function_name == "get_ebitda":
        return "metric", data
    
    elif function_name == "get_cash_runway":
        return "metric", data
    
    return None, data

def format_response(text, data, chart_type):
    """
    Format the response for display.
    Returns a dictionary with text, data, and chart_type.
    """
    return {
        "text": text,
        "data": data,
        "chart_type": chart_type
    }