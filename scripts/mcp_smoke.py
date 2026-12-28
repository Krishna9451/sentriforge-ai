"""Exercise real MCP stdio discovery and calls against the bundled server."""
import asyncio, sys, json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params=StdioServerParameters(command=sys.executable,args=['-m','sentriforge.mcp_server'],env={'RETRIEVAL_BACKEND':'tfidf'})
    async with stdio_client(params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            tools={t.name for t in (await session.list_tools()).tools}
            cases = {
                'analyze_scenario': {
                    'scenario': 'mixed'
                },
                'search_manuals': {
                    'query': 'temperature alarm'
                 },
                'propose_tests': {
                    'scenario': 'mixed'
                },
                'get_alarm_details': {
                    'sensor': 'temperature'
                }
}
            assert set(cases)<=tools, tools
            results={}
            for name,args in cases.items():
                result=await session.call_tool(name,arguments=args)
                assert not result.isError and result.content, name
                results[name]='passed'
            print(json.dumps({'tools':sorted(tools),'results':results},indent=2))
if __name__=='__main__': asyncio.run(main())
