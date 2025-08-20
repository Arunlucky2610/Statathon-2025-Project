#!/bin/bash

# Mana-Survey 🇮🇳 - Quick Setup Script

echo "🇮🇳 Setting up Mana-Survey..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Run migrations
echo "Setting up database..."
python manage.py makemigrations
python manage.py migrate

# Create initial data
echo "Creating initial survey data..."
python manage.py create_initial_surveys

# Create superuser if it doesn't exist
echo "Setting up admin user..."
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@manasurvey.gov.in', 'admin123')
    print('Admin user created with password: admin123')
else:
    print('Admin user already exists')
"

# Set admin password
python manage.py set_admin_password admin123

echo "✅ Setup complete!"
echo ""
echo "🚀 To start the server, run:"
echo "   python manage.py runserver"
echo ""
echo "🌐 Then visit: http://127.0.0.1:8000/"
echo ""
echo "👨‍💼 Admin panel: http://127.0.0.1:8000/admin/"
echo "   Username: admin"
echo "   Password: admin123"
echo ""
echo "📱 Test Credentials:"
echo "   Citizen: Any mobile number + OTP (check console)"
echo "   Government: admin / admin123"
