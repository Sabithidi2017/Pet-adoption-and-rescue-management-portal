# Pet Adoption and Rescue Management Portal

A comprehensive web application built with Django for managing pet adoptions, facilitating pet rescue operations, and connecting pet owners with potential adopters.

## Features

### 🐾 Pet Management
- **Pet Listings**: Browse available pets for adoption
- **Pet Details**: View comprehensive information about each pet including photos, breed, color, and location
- **Add Pets**: Registered users can submit pets for adoption
- **Pet Photos**: Image upload support for pet profiles

### 📋 Reports System
- **Lost Pet Reports**: Report missing pets with detailed information
- **Found Pet Reports**: Report found stray animals
- **Adoption Requests**: Submit requests for specific pet types
- **Report Management**: Track and manage all pet-related reports

### 👤 User Management
- **User Registration**: Create new user accounts
- **User Authentication**: Secure login/logout functionality
- **User Profiles**: Manage personal information and contact details
- **Role-based Access**: Different permissions for regular users and administrators

### 🛠️ Admin Dashboard
- **Report Oversight**: View and manage all submitted reports
- **User Management**: Admin controls for user accounts
- **System Statistics**: Dashboard with key metrics and insights
- **Report Status Updates**: Approve, reject, or update report statuses

## Technology Stack

- **Backend**: Django 3.0.3
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript
- **Image Handling**: Pillow (PIL)
- **Authentication**: Django's built-in authentication system

## Installation

### Prerequisites
- Python 3.6+
- pip (Python package manager)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/Springboard-Internship-2025/Pet-Adoption-and-Rescue-Management-Portal_November_Batch-5_2025.git
   cd Pet-Adoption-and-Rescue-Management-Portal_November_Batch-5_2025
   ```

2. **Navigate to the project directory**
   ```bash
   cd wisdompets
   ```

3. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r ../requirements.txt
   ```

5. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

6. **Load initial pet data (optional)**
   ```bash
   python manage.py load_pet_data
   ```

7. **Create a superuser for admin access**
   ```bash
   python manage.py createsuperuser
   ```

8. **Start the development server**
   ```bash
   python manage.py runserver
   ```

9. **Access the application**
   - Open your browser and go to `http://127.0.0.1:8000/`
   - Admin interface: `http://127.0.0.1:8000/admin/`

## Usage

### For Regular Users
1. **Register/Login**: Create an account or log in to access full features
2. **Browse Pets**: View available pets on the home page
3. **View Details**: Click on pet names to see detailed information
4. **Submit Reports**: Report lost/found pets or make adoption requests
5. **Manage Profile**: Update your personal information

### For Administrators
1. **Access Dashboard**: Use admin credentials to access the admin dashboard
2. **Manage Reports**: Review and update the status of submitted reports
3. **User Oversight**: Monitor user accounts and activities
4. **System Management**: Access Django admin interface for full system control

## Project Structure

```
wisdompets/
├── wisdompets/          # Main Django project
│   ├── settings.py      # Project settings
│   ├── urls.py         # Main URL configuration
│   └── wsgi.py         # WSGI configuration
├── adoptions/          # Main app
│   ├── models.py       # Database models
│   ├── views.py        # View functions
│   ├── urls.py         # App URL patterns
│   ├── forms.py        # Django forms
│   ├── templates/      # HTML templates
│   ├── static/         # Static files (CSS, JS, images)
│   └── migrations/     # Database migrations
├── media/              # User-uploaded files
├── static/             # Static files
├── manage.py           # Django management script
└── requirements.txt    # Python dependencies
```

## Models

- **UserProfile**: Extended user information
- **Pet**: Pet information and photos
- **Vaccine**: Vaccine records
- **Report**: Lost/found/adoption request reports

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built as part of the Springboard Internship Program
- Uses Django web framework
- Inspired by real-world pet adoption platforms
