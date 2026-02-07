from flask import Flask
from controllers.rumour_controller import rumour_bp

app = Flask(__name__, template_folder='views/templates', static_folder='static')
app.secret_key = 'rumor-tracking-secret-key'

app.register_blueprint(rumour_bp)

if __name__ == '__main__':
	app.run(debug=True, port=5000)
