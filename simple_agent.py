import os
from dotenv import load_dotenv

load_dotenv()


class SimpleAgent:

    def __init__(self, name="SimpleAgent", use_aws=False):
        self.name = name
        self.aws_ready = False

        if use_aws:
            self._setup_aws()

    def _setup_aws(self):
        try:
            import boto3
            aws_key = os.getenv('AWS_ACCESS_KEY_ID')
            aws_secret = os.getenv('AWS_SECRET_ACCESS_KEY')
            aws_region = os.getenv('AWS_REGION_NAME', 'us-east-1')

            if aws_key and aws_secret:
                self.sns = boto3.client('sns', aws_access_key_id=aws_key,
                                       aws_secret_access_key=aws_secret,
                                       region_name=aws_region)
                self.aws_ready = True
                print(f"✓ AWS connected ({aws_region})")
        except Exception as e:
            print(f"⚠ AWS failed: {e}")

    def decide(self, percept):
        if 'temperature' in percept:
            temp = percept['temperature']
            if temp > 26:
                return f"Turn on AC ({temp}°C)"
            elif temp < 18:
                return f"Turn on heater ({temp}°C)"
            else:
                return f"Comfortable ({temp}°C)"

        if 'motion' in percept and percept['motion']:
            return "Motion detected!"

        return "No action"

    def send_alert(self, topic_arn, message):
        if not self.aws_ready:
            return False
        try:
            self.sns.publish(TopicArn=topic_arn, Message=message)
            print("✓ Alert sent")
            return True
        except Exception as e:
            print(f"⚠ Alert failed: {e}")
            return False

    def act(self, environment):
        action = self.decide(environment)
        print(f"[{self.name}] {environment} → {action}")
        return action


if __name__ == "__main__":
    print("Simple Reflex Agent\n")

    agent = SimpleAgent("MyAgent")
    agent.act({'temperature': 30})
    agent.act({'temperature': 20})

    print("\nWith AWS:")
    aws_agent = SimpleAgent("AWSAgent", use_aws=True)
    aws_agent.act({'temperature': 35})
