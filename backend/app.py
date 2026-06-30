import sys
import os

# Allow importing sibling modules directly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, send_from_directory, jsonify
from database import init_db, close_db
from routes import auth_routes, asset_routes, cal_routes, \
                   schedule_routes, report_routes, admin_routes

app = Flask(__name__, static_folder='../frontend', static_url_path='')
app.config['SECRET_KEY'] = 'change-this-in-production-pear-caltrack-2025'

# Register blueprints
app.register_blueprint(auth_routes.bp,     url_prefix='/api/auth')
app.register_blueprint(asset_routes.bp,    url_prefix='/api')
app.register_blueprint(cal_routes.bp,      url_prefix='/api')
app.register_blueprint(schedule_routes.bp, url_prefix='/api/schedule')
app.register_blueprint(report_routes.bp,   url_prefix='/api/reports')
app.register_blueprint(admin_routes.bp,    url_prefix='/api/admin')

app.teardown_appcontext(close_db)


@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path.startswith('api/'):
        return jsonify({'error': 'Not found'}), 404
    # Serve login.html for the login route
    if path == 'login.html':
        return send_from_directory('../frontend', 'login.html')
    # Default: serve index.html for all other paths (SPA)
    return send_from_directory('../frontend', 'index.html')


if __name__ == '__main__':
    init_db()
    # Run seed scripts if DB is fresh
    from seed_runner import run_seeds
    run_seeds()
    app.run(debug=True, port=5000, threaded=True)
