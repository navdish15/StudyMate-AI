import flask
import flask_cors
import dotenv
import pymysql
import pypdf

print("All libraries imported successfully!")

print("Flask:", flask.__version__ if hasattr(flask, "__version__") else "Installed")
print("Flask-CORS: Installed")
print("Python-dotenv: Installed")
print("PyMySQL: Installed")
print("PyPDF:", pypdf.__version__)