import json
from google import genai
from google.genai import types

from config import GEMINI_API_KEY
from agent.tool_registry import tools

from tools.web_search import web_search
from tools.calculator import calculator


class ToolAgent:

    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model = "gemini-3.5-flash-lite"
        
        # Convert tools to FunctionDeclaration format
        function_declarations = []
        for tool in tools:
            func_decl = tool.get('function', {})
            parameters = func_decl.get('parameters', {})
            props = parameters.get('properties', {})
            
            # Build parameter schema
            params_props = {}
            for param_name, param_def in props.items():
                params_props[param_name] = types.Schema(
                    type=self._map_type(param_def.get('type', 'string')),
                    description=param_def.get('description', '')
                )
            
            function_declarations.append(
                types.FunctionDeclaration(
                    name=func_decl.get('name'),
                    description=func_decl.get('description', ''),
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties=params_props,
                        required=parameters.get('required', [])
                    )
                )
            )
        
        # Create Tool object with function_declarations
        self.tool = types.Tool(
            function_declarations=function_declarations
        )

    def _map_type(self, py_type):
        """Map Python types to Gemini Schema types."""
        type_map = {
            'string': types.Type.STRING,
            'str': types.Type.STRING,
            'integer': types.Type.INTEGER,
            'int': types.Type.INTEGER,
            'number': types.Type.NUMBER,
            'float': types.Type.NUMBER,
            'boolean': types.Type.BOOLEAN,
            'bool': types.Type.BOOLEAN,
            'array': types.Type.ARRAY,
            'object': types.Type.OBJECT,
            'dict': types.Type.OBJECT,
        }
        return type_map.get(str(py_type).lower(), types.Type.STRING)

    def ask(self, question):
        # Build initial message
        contents = [
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=question)]
            )
        ]

        max_turns = 5
        for turn in range(max_turns):
            use_tools = [self.tool] if turn < max_turns - 1 else None
            response = self.client.models.generate_content(
                model=self.model,
                contents=contents,
                config=types.GenerateContentConfig(
                    tools=use_tools
                )
            )

            if response.candidates and len(response.candidates) > 0:
                content = response.candidates[0].content
                parts = content.parts
                
                if parts:
                    first_part = parts[0]
                    
                    if getattr(first_part, 'function_call', None) is not None:
                        function_call = first_part.function_call
                        function_name = function_call.name
                        arguments = dict(function_call.args)
                        
                        if function_name == "web_search":
                            observation = web_search(**arguments)
                        elif function_name == "calculator":
                            observation = calculator(**arguments)
                        else:
                            observation = f"Unknown function: {function_name}"
                        
                        print("\nTool Selected:", function_name)
                        print("Observation:", observation)
                        
                        # Add model's function call
                        contents.append(
                            types.Content(
                                role="model",
                                parts=[first_part]
                            )
                        )
                        
                        # Add tool response
                        contents.append(
                            types.Content(
                                role="user",
                                parts=[types.Part.from_function_response(
                                    name=function_name,
                                    response={"output": observation}
                                )]
                            )
                        )
                    else:
                        if getattr(first_part, 'text', None):
                            return first_part.text
                        return response.text if response.text else str(content)
                else:
                    return "No content in response"
            else:
                return "No candidates in response"
        return "Reached maximum turn limit without generating a final response."