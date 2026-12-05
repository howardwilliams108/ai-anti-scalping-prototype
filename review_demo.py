"""Run the review assistant offline, or explicitly opt into Gemini."""
import argparse
from models import Order
from services import OrderService
from review_assistant import AIReviewAssistant
from gemini_client import GeminiClient


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--gemini', action='store_true')
    args = parser.parse_args()
    service = OrderService()
    result = service.analyze_order(Order('DEMO-1', 'SYNTHETIC-1', 'GW-LAUNCH-BOX', 3, 2, 3))
    assistant = AIReviewAssistant(GeminiClient() if args.gemini else None)
    brief = assistant.create_brief(result)
    print(brief.status)
    print(brief.text)


if __name__ == '__main__':
    main()
