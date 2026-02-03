"""
Development Helper Scripts
Quick commands for common development tasks
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def print_menu():
    """Display menu of available commands"""
    print("\n" + "="*60)
    print("🛠️  AI Interview - Development Tools")
    print("="*60)
    print("\n Available commands:")
    print("  1. Start dev server (with reload)")
    print("  2. Initialize database")
    print("  3. Create new migration")
    print("  4. Apply migrations")
    print("  5. Rollback migration")
    print("  6. Reset database (⚠️  DANGEROUS)")
    print("  7. Seed sample data")
    print("  8. Check services (PostgreSQL, Redis)")
    print("  9. View logs")
    print("  0. Exit")
    print("="*60)


def start_server():
    """Start development server"""
    print("\n🚀 Starting development server...")
    os.system("python -m uvicorn app.main:app --reload --port 8000")


def init_database():
    """Initialize database"""
    print("\n📊 Initializing database...")
    os.system("python scripts/init_db.py")


def create_migration():
    """Create new migration"""
    message = input("\n📝 Enter migration message: ")
    print(f"\n🔨 Creating migration: {message}")
    os.system(f'alembic revision --autogenerate -m "{message}"')


def apply_migrations():
    """Apply pending migrations"""
    print("\n⬆️  Applying migrations...")
    os.system("alembic upgrade head")


def rollback_migration():
    """Rollback last migration"""
    confirm = input("\n⚠️  Rollback last migration? (yes/no): ")
    if confirm.lower() == 'yes':
        print("\n⬇️  Rolling back...")
        os.system("alembic downgrade -1")
    else:
        print("❌ Cancelled")


def reset_database():
    """Reset database (dangerous)"""
    print("\n⚠️  WARNING: This will DELETE ALL DATA!")
    confirm = input("Type 'RESET' to confirm: ")
    if confirm == 'RESET':
        print("\n🔥 Resetting database...")
        os.system("alembic downgrade base")
        os.system("python scripts/init_db.py")
    else:
        print("❌ Cancelled")


def seed_data():
    """Seed sample data"""
    print("\n🌱 Seeding sample data...")
    # TODO: Create seed script
    print("⚠️  Seed script not yet implemented")


def check_services():
    """Check if services are running"""
    print("\n🔍 Checking services...")
    
    # Check PostgreSQL
    print("\n📊 PostgreSQL:")
    result = os.system("psql -U postgres -c 'SELECT version();' 2>nul")
    if result == 0:
        print("  ✅ Running")
    else:
        print("  ❌ Not running or not accessible")
    
    # Check Redis
    print("\n💾 Redis:")
    result = os.system("redis-cli ping 2>nul")
    if result == 0:
        print("  ✅ Running")
    else:
        print("  ❌ Not running")
    
    print()


def view_logs():
    """View recent logs"""
    print("\n📋 Recent logs:")
    # In development, logs go to stdout
    print("💡 Check terminal where server is running")
    print("   Or run: python -m uvicorn app.main:app --log-level debug")


def main():
    """Main function"""
    while True:
        print_menu()
        choice = input("\n➤ Select option (0-9): ").strip()
        
        if choice == '1':
            start_server()
        elif choice == '2':
            init_database()
        elif choice == '3':
            create_migration()
        elif choice == '4':
            apply_migrations()
        elif choice == '5':
            rollback_migration()
        elif choice == '6':
            reset_database()
        elif choice == '7':
            seed_data()
        elif choice == '8':
            check_services()
        elif choice == '9':
            view_logs()
        elif choice == '0':
            print("\n👋 Goodbye!")
            break
        else:
            print("\n❌ Invalid option. Try again.")
        
        input("\n✅ Press Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)
