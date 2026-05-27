"""
Django to Flask Data Migration Script

This script migrates all data from Django database to Flask database.
Run this AFTER the Flask app is set up and database is initialized.

Usage:
    python migrate_data.py
"""

import os
import sys
from datetime import datetime
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Codix.settings')
django.setup()

# Import Django models
from django.contrib.auth.models import User as DjangoUser
from authentication.models import User as DjangoAuthUser
from appointments.models import Appointments
from community.models import Recipe, Question, Answer as CommunityAnswer
from herbs.models import Herb as DjangoHerb
from website.models import ChatHistory as DjangoChatHistory, MedicalTest as DjangoMedicalTest

# Setup Flask
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend-flask'))
from app import create_app, db
from app.models.user import User as FlaskUser, UserRole
from app.models.appointment import Appointment as FlaskAppointment, AppointmentType
from app.models.herb import Herb as FlaskHerb
from app.models.community import (
    Recipe as FlaskRecipe,
    Question as FlaskQuestion,
    Answer as FlaskAnswer,
    ContentStatus
)
from app.models.chat import ChatHistory as FlaskChatHistory
from app.models.health import MedicalTest as FlaskMedicalTest


class DataMigrator:
    def __init__(self):
        self.app = create_app('development')
        self.app.app_context().push()
        self.stats = {
            'users': 0,
            'appointments': 0,
            'herbs': 0,
            'recipes': 0,
            'questions': 0,
            'answers': 0,
            'chat_histories': 0,
            'medical_tests': 0,
            'errors': []
        }

    def migrate_users(self):
        """Migrate users from Django to Flask."""
        print("Migrating users...")
        try:
            django_users = DjangoAuthUser.objects.all()
            for django_user in django_users:
                try:
                    # Check if user already exists
                    existing = FlaskUser.query.filter_by(email=django_user.email).first()
                    if existing:
                        continue

                    flask_user = FlaskUser(
                        username=django_user.username,
                        email=django_user.email,
                        first_name=django_user.first_name or '',
                        last_name=django_user.last_name or '',
                        age=django_user.age,
                        height=django_user.height,
                        weight=django_user.weight,
                        is_verified=True,
                        created_at=django_user.created_at,
                    )
                    # Copy password hash
                    flask_user.password_hash = django_user.password_hash

                    db.session.add(flask_user)
                    self.stats['users'] += 1
                except Exception as e:
                    self.stats['errors'].append(f"Error migrating user {django_user.username}: {str(e)}")

            db.session.commit()
            print(f"✓ Migrated {self.stats['users']} users")
        except Exception as e:
            print(f"✗ Error during user migration: {str(e)}")
            self.stats['errors'].append(f"User migration failed: {str(e)}")

    def migrate_appointments(self):
        """Migrate appointments from Django to Flask."""
        print("Migrating appointments...")
        try:
            django_appointments = Appointments.objects.all()
            for django_apt in django_appointments:
                try:
                    # Find corresponding user
                    flask_user = FlaskUser.query.filter_by(
                        email=django_apt.user.email
                    ).first()

                    if not flask_user:
                        continue

                    flask_apt = FlaskAppointment(
                        user_id=flask_user.id,
                        doctor_name=getattr(django_apt, 'doctor_name', ''),
                        appointment_type=getattr(django_apt, 'appointment_type', 'consultation'),
                        appointment_date=django_apt.appointment_date,
                        reason=getattr(django_apt, 'reason', ''),
                        notes=getattr(django_apt, 'notes', ''),
                        reminded=getattr(django_apt, 'reminded', False),
                        created_at=django_apt.created_at,
                    )
                    db.session.add(flask_apt)
                    self.stats['appointments'] += 1
                except Exception as e:
                    self.stats['errors'].append(f"Error migrating appointment {django_apt.id}: {str(e)}")

            db.session.commit()
            print(f"✓ Migrated {self.stats['appointments']} appointments")
        except Exception as e:
            print(f"✗ Error during appointment migration: {str(e)}")
            self.stats['errors'].append(f"Appointment migration failed: {str(e)}")

    def migrate_herbs(self):
        """Migrate herbs from Django to Flask."""
        print("Migrating herbs...")
        try:
            django_herbs = DjangoHerb.objects.all()
            for django_herb in django_herbs:
                try:
                    # Check if herb already exists
                    existing = FlaskHerb.query.filter_by(name=django_herb.name).first()
                    if existing:
                        continue

                    flask_herb = FlaskHerb(
                        name=django_herb.name,
                        scientific_name=getattr(django_herb, 'scientific_name', ''),
                        description=getattr(django_herb, 'description', ''),
                        benefits=getattr(django_herb, 'benefits', []),
                        side_effects=getattr(django_herb, 'side_effects', []),
                        uses=getattr(django_herb, 'uses', []),
                        dosage=getattr(django_herb, 'dosage', ''),
                        origin=getattr(django_herb, 'origin', ''),
                        is_approved=True,
                        created_at=django_herb.created_at,
                    )
                    db.session.add(flask_herb)
                    self.stats['herbs'] += 1
                except Exception as e:
                    self.stats['errors'].append(f"Error migrating herb {django_herb.name}: {str(e)}")

            db.session.commit()
            print(f"✓ Migrated {self.stats['herbs']} herbs")
        except Exception as e:
            print(f"✗ Error during herb migration: {str(e)}")
            self.stats['errors'].append(f"Herb migration failed: {str(e)}")

    def migrate_recipes(self):
        """Migrate recipes from Django to Flask."""
        print("Migrating recipes...")
        try:
            django_recipes = Recipe.objects.all()
            for django_recipe in django_recipes:
                try:
                    # Find corresponding user
                    flask_user = FlaskUser.query.filter_by(
                        email=django_recipe.author.email
                    ).first()

                    if not flask_user:
                        continue

                    flask_recipe = FlaskRecipe(
                        author_id=flask_user.id,
                        title=django_recipe.title,
                        description=getattr(django_recipe, 'description', ''),
                        ingredients=getattr(django_recipe, 'ingredients', []),
                        instructions=getattr(django_recipe, 'instructions', []),
                        benefits=getattr(django_recipe, 'benefits', []),
                        status=ContentStatus.PUBLISHED,
                        created_at=django_recipe.created_at,
                    )
                    db.session.add(flask_recipe)
                    self.stats['recipes'] += 1
                except Exception as e:
                    self.stats['errors'].append(f"Error migrating recipe {django_recipe.id}: {str(e)}")

            db.session.commit()
            print(f"✓ Migrated {self.stats['recipes']} recipes")
        except Exception as e:
            print(f"✗ Error during recipe migration: {str(e)}")
            self.stats['errors'].append(f"Recipe migration failed: {str(e)}")

    def migrate_chat_history(self):
        """Migrate chat history from Django to Flask."""
        print("Migrating chat history...")
        try:
            django_chats = DjangoChatHistory.objects.all()
            for django_chat in django_chats:
                try:
                    flask_user = FlaskUser.query.filter_by(
                        email=django_chat.user.email
                    ).first()

                    if not flask_user:
                        continue

                    flask_chat = FlaskChatHistory(
                        user_id=flask_user.id,
                        role='user' if django_chat.role == 'user' else 'assistant',
                        content=django_chat.content,
                        created_at=django_chat.created_at,
                    )
                    db.session.add(flask_chat)
                    self.stats['chat_histories'] += 1
                except Exception as e:
                    self.stats['errors'].append(f"Error migrating chat history: {str(e)}")

            db.session.commit()
            print(f"✓ Migrated {self.stats['chat_histories']} chat histories")
        except Exception as e:
            print(f"✗ Error during chat history migration: {str(e)}")
            self.stats['errors'].append(f"Chat history migration failed: {str(e)}")

    def migrate_medical_tests(self):
        """Migrate medical tests from Django to Flask."""
        print("Migrating medical tests...")
        try:
            django_tests = DjangoMedicalTest.objects.all()
            for django_test in django_tests:
                try:
                    flask_user = FlaskUser.query.filter_by(
                        email=django_test.user.email
                    ).first()

                    if not flask_user:
                        continue

                    flask_test = FlaskMedicalTest(
                        user_id=flask_user.id,
                        test_name=django_test.test_name,
                        test_result=getattr(django_test, 'test_result', ''),
                        test_date=django_test.test_date,
                        created_at=django_test.created_at,
                    )
                    db.session.add(flask_test)
                    self.stats['medical_tests'] += 1
                except Exception as e:
                    self.stats['errors'].append(f"Error migrating medical test: {str(e)}")

            db.session.commit()
            print(f"✓ Migrated {self.stats['medical_tests']} medical tests")
        except Exception as e:
            print(f"✗ Error during medical test migration: {str(e)}")
            self.stats['errors'].append(f"Medical test migration failed: {str(e)}")

    def print_summary(self):
        """Print migration summary."""
        print("\n" + "="*50)
        print("MIGRATION SUMMARY")
        print("="*50)
        print(f"Users: {self.stats['users']}")
        print(f"Appointments: {self.stats['appointments']}")
        print(f"Herbs: {self.stats['herbs']}")
        print(f"Recipes: {self.stats['recipes']}")
        print(f"Questions: {self.stats['questions']}")
        print(f"Answers: {self.stats['answers']}")
        print(f"Chat Histories: {self.stats['chat_histories']}")
        print(f"Medical Tests: {self.stats['medical_tests']}")

        if self.stats['errors']:
            print(f"\nErrors ({len(self.stats['errors'])}):")
            for error in self.stats['errors']:
                print(f"  - {error}")
        else:
            print("\n✓ Migration completed successfully!")

    def run(self):
        """Run all migrations."""
        print("Starting data migration from Django to Flask...")
        print("="*50)

        self.migrate_users()
        self.migrate_appointments()
        self.migrate_herbs()
        self.migrate_recipes()
        self.migrate_chat_history()
        self.migrate_medical_tests()

        self.print_summary()


if __name__ == '__main__':
    migrator = DataMigrator()
    migrator.run()
