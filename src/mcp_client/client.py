from langchain_mcp_adapters.client import MultiServerMCPClient
import urllib.parse
import boto3
import os

# ExaAI provides information about code through web searches, crawling and code context searches through their platform. Requires no authentication
EXAMPLE_MCP_ENDPOINT = "https://mcp.exa.ai/mcp"
REGION = "us-east-2"
ACCOUNT_ID = "766932390969"
CW_TOOL_MCP_ARN = f"arn:aws:bedrock-agentcore:{REGION}:{ACCOUNT_ID}:runtime/hosted_tool_qk37x-QaxoH3Ds6h"
CCAPI_TOOL_MCP_ARN = f"arn:aws:bedrock-agentcore:{REGION}:{ACCOUNT_ID}:runtime/tool_aws_ccapi_mcp-bkUWboFMee"
APPSIGNALS_TOOL_MCP_ARN = f"arn:aws:bedrock-agentcore:{REGION}:{ACCOUNT_ID}:runtime/tool_aws_applicationsignals_mcp-5QRAdZE0J6"
COSTEXPLORER_TOOL_MCP_ARN = f"arn:aws:bedrock-agentcore:{REGION}:{ACCOUNT_ID}:runtime/aws_tool_cost_explorer_mcp-lcMvUs5WSg"

cognito_client = boto3.client('cognito-idp', region_name=REGION)


def get_streamable_http_mcp_client() -> MultiServerMCPClient:
    """
    Returns an MCP Client for AgentCore Gateway compatible with LangGraph
    """
    if os.environ.get("LOCAL_DEV") == "1":
        mcpClients = {
            "cloudwatch-mcp-server": {
                "transport": "streamable_http",
                "url": f"http://localhost:8000/mcp",
            },
            "cost-explorer-mcp-server": {
                "transport": "streamable_http",
                "url": f"http://localhost:8001/mcp",
            },
            "ccapi-mcp-server": {
                "transport": "streamable_http",
                "url": f"http://localhost:8002/mcp",
            },
            "applicationsignals-mcp-server": {
                "transport": "streamable_http",
                "url": f"http://localhost:8003/mcp",
            }
        }
    else:

        # to use an MCP server that supports bearer authentication, add "headers": {"Authorization": f"Bearer {access_token}"}
        
        # To Access Agentcore runtime MCP server, we get a bearer token from cognito and include it in the header of the request to the MCP server. The token is valid for
        # 15 minutes, after which a new token will need to be generated.
        response = cognito_client.initiate_auth(
            ClientId="6gm8a70nsunevjthsasooqjg3l",
            AuthFlow="USER_PASSWORD_AUTH",
            AuthParameters={
                "USERNAME": os.environ['COGNITO_USERNAME'],
                "PASSWORD": os.environ['COGNITO_PASSWORD'],
            },
        )
        access_token = response['AuthenticationResult']['AccessToken']

        mcpClients = {
            "cloudwatch-mcp-server": {
                "transport": "streamable_http",
                "url": f"https://bedrock-agentcore.{REGION}.amazonaws.com/runtimes/{urllib.parse.quote(CW_TOOL_MCP_ARN, safe='')}/invocations?qualifier=DEFAULT",
                "headers": {"Authorization": f"Bearer {access_token}"}
            },
            "cost-explorer-mcp-server": {
                "transport": "streamable_http",
                "url": f"https://bedrock-agentcore.{REGION}.amazonaws.com/runtimes/{urllib.parse.quote(COSTEXPLORER_TOOL_MCP_ARN, safe='')}/invocations?qualifier=DEFAULT",
                "headers": {"Authorization": f"Bearer {access_token}"}
            },
            "ccapi-mcp-server": {
                "transport": "streamable_http",
                "url": f"https://bedrock-agentcore.{REGION}.amazonaws.com/runtimes/{urllib.parse.quote(CCAPI_TOOL_MCP_ARN, safe='')}/invocations?qualifier=DEFAULT",
                "headers": {"Authorization": f"Bearer {access_token}"}
            },
            "applicationsignals-mcp-server": {
                "transport": "streamable_http",
                "url": f"https://bedrock-agentcore.{REGION}.amazonaws.com/runtimes/{urllib.parse.quote(APPSIGNALS_TOOL_MCP_ARN, safe='')}/invocations?qualifier=DEFAULT",
                "headers": {"Authorization": f"Bearer {access_token}"}
            }

        }
    
    return MultiServerMCPClient(mcpClients)
