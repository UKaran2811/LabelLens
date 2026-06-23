from google import genai

client = genai.Client(api_key="AQ.Ab8RN6IhmWYDE4jGIMIKeaYTqsFcQT4uz7UIafFUjSMiwyqDtg")

interaction = client.interactions.create(
    model="gemini-3.5-flash",
    input="explain why sky is blue like i m 5"
)
print(interaction.output_text)