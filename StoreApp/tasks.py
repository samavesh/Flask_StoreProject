import os
import requests
import jinja2
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()            # Load environment variables from a .env file into the application's environment. This allows the application to access sensitive information, such as API keys and configuration settings, without hardcoding them into the source code. By using environment variables, the application can be easily configured for different environments (e.g., development, testing, production) without modifying the codebase.

DOMAIN = os.getenv("MAILGUN_DOMAIN")
MAILGUN_API_KEY = os.getenv("MAILGUN_API_KEY")

BASE_DIR = Path(__file__).resolve().parent

template_loader = jinja2.FileSystemLoader(BASE_DIR / "templates")           # The template_loader variable is defined as an instance of jinja2.FileSystemLoader, which is responsible for loading templates from the file system. It is initialized with the path to the "templates" directory located in the same directory as the current script (BASE_DIR). This allows the application to locate and load HTML templates for rendering email content or other purposes.
template_env = jinja2.Environment(loader=template_loader)               # The template_env variable is defined as an instance of jinja2.Environment, which represents the Jinja2 template environment. It is initialized with the template_loader, allowing the application to render templates using the loaded templates from the "templates" directory. The template environment provides methods for rendering templates with dynamic data and generating the final output (e.g., HTML content for emails).

def render_template(template_filename, **context):                # The render_template function is defined to render a Jinja2 template with the provided context. It takes the template_filename as an argument, which specifies the name of the template file to be rendered. The **context parameter allows passing additional keyword arguments that will be used as variables in the template. The function retrieves the specified template from the template_env and renders it with the provided context, returning the final rendered output (e.g., HTML content for emails).
    return template_env.get_template(template_filename).render(**context)

def send_simple_message(to, subject, body, html):
    return requests.post(
  		f"https://api.mailgun.net/v3/{DOMAIN}/messages",
  		auth=("api", MAILGUN_API_KEY),
  		data={"from": f"Matt Dunn <mailgun@{DOMAIN}>",
			"to": [to],
  			"subject": subject,
  			"text": body,
            "html": html
            })


def send_user_registration_email(email, username):
    send_simple_message(
        email,
        "Successfully signed up!",
        f"Hello {username}!,\n\nYou have successfully signed up to the Stores REST API",
        # Render the HTML template for the email body
        render_template("email/action.html", username=username)
    )