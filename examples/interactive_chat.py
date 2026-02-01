"""
Example: Interactive chat with the Research Assistant.

This script provides an interactive chat interface for the research assistant.
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

# Set Google API key as environment variable (required by ADK)
os.environ.setdefault("GOOGLE_API_KEY", os.getenv("GOOGLE_API_KEY", ""))

from google.adk.runners import InMemoryRunner

from research_assistant.agent import root_agent
from research_assistant.tracing import instrument_adk_with_opik
from research_assistant.config import config

import opik
from opik import track


# Initialize Opik tracing
instrument_adk_with_opik()


class ChatSession:
    """Interactive chat session with the research assistant."""
    
    def __init__(self):
        self.runner = InMemoryRunner(
            agent=root_agent,
            app_name="research-assistant-chat",
        )
        self.session = None
        self.session_id = None
    
    async def initialize(self):
        """Initialize the chat session."""
        self.session = await self.runner.session_service.create_session(
            app_name="research-assistant-chat",
            user_id="interactive-user",
        )
        self.session_id = self.session.id
        print("✅ Chat session initialized!")
    
    @track(name="chat_turn", tags=["interactive", "chat"])
    async def send_message(self, message: str) -> str:
        """
        Send a message and get a response.
        
        Args:
            message: User message
            
        Returns:
            Agent response
        """
        response_parts = []
        
        async for event in self.runner.run_async(
            user_id="interactive-user",
            session_id=self.session_id,
            new_message=message,
        ):
            if hasattr(event, 'content') and event.content:
                if hasattr(event.content, 'parts'):
                    for part in event.content.parts:
                        if hasattr(part, 'text') and part.text:
                            print(part.text, end="", flush=True)
                            response_parts.append(part.text)
        
        print()  # New line after response
        return "".join(response_parts)


async def main():
    """Run the interactive chat."""
    
    print("\n" + "="*60)
    print("💬 Research Assistant Interactive Chat")
    print("="*60)
    print("\nCommands:")
    print("  - Type your message and press Enter")
    print("  - Type 'quit' or 'exit' to end the session")
    print("  - Type 'clear' to start a new conversation")
    print("="*60 + "\n")
    
    # Validate configuration
    try:
        config.validate()
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        return
    
    chat = ChatSession()
    await chat.initialize()
    
    print("\n🤖 Research Assistant: Hello! I'm your research coordinator.")
    print("   I can help you research topics, analyze information, and create content.")
    print("   What would you like to explore today?\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit']:
                print("\n👋 Goodbye! View your traces in Opik Dashboard.")
                break
            
            if user_input.lower() == 'clear':
                await chat.initialize()
                print("🔄 Conversation cleared. Starting fresh!\n")
                continue
            
            print("\n🤖 Research Assistant: ", end="")
            await chat.send_message(user_input)
            print()
            
        except KeyboardInterrupt:
            print("\n\n👋 Session interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            continue
    
    # Flush traces
    opik.flush_tracker()
    print(f"\n✅ Traces saved to: {config.opik_project_name}")


if __name__ == "__main__":
    asyncio.run(main())
