import os
from dotenv import load_dotenv
from ascend import Ascend

def main():
    """Simple console-based version of the Ascent AI app"""
    print("\n🚀 Welcome to Ascent AI! 🚀")
    print("Your personalized AI learning mentor")
    print("-----------------------------------")
    
    # Load environment variables and initialize Ascend
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        print("❌ Google Gemini API key not found. Please set your GOOGLE_API_KEY environment variable.")
        return
    
    try:
        # Initialize the Ascend instance
        mentor = Ascend(api_key)
        
        # Display first message
        first_question = "👋 Tell me, what do you want to learn or achieve?"
        print(f"\n🤖 {first_question}")
        mentor.memory.chat_memory.add_ai_message(first_question)
        
        # Main conversation loop
        while True:
            user_input = input("\n💭 Your response: ")
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("\n🎓 Keep learning and growing! See you next time!")
                break
            
            # Add user message to memory and get response
            mentor.memory.chat_memory.add_user_message(user_input)
            response = mentor.run_phase(user_input)
            mentor.memory.chat_memory.add_ai_message(response)
            
            # Display the response
            print(f"\n🤖 {response}")
            
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        print("Please check your API key and internet connection.")

if __name__ == "__main__":
    main()