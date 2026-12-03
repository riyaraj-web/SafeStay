#!/usr/bin/env python3
"""
Verify SafeStay project completeness
Run this to check all components are in place
"""
import os
from pathlib import Path

def check_file(path, description):
    """Check if a file exists"""
    exists = os.path.exists(path)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {path}")
    return exists

def check_dir(path, description):
    """Check if a directory exists"""
    exists = os.path.isdir(path)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {path}")
    return exists

def main():
    print("=" * 70)
    print("SafeStay Project Verification")
    print("=" * 70)
    print()
    
    checks = []
    
    # Root files
    print("📁 Root Configuration Files")
    checks.append(check_file("docker-compose.yml", "Docker Compose"))
    checks.append(check_file(".env", "Environment file"))
    checks.append(check_file(".env.example", "Environment template"))
    checks.append(check_file("Makefile", "Makefile"))
    checks.append(check_file("README.md", "README"))
    checks.append(check_file("QUICK_START.md", "Quick Start Guide"))
    checks.append(check_file("DEPLOYMENT.md", "Deployment Guide"))
    checks.append(check_file("PROJECT_STATUS.md", "Project Status"))
    checks.append(check_file("LICENSE", "License"))
    checks.append(check_file("nginx.conf", "Nginx Config"))
    print()
    
    # Backend structure
    print("🐍 Backend Structure")
    checks.append(check_dir("backend", "Backend directory"))
    checks.append(check_dir("backend/app", "App directory"))
    checks.append(check_file("backend/app/main.py", "Main FastAPI app"))
    checks.append(check_dir("backend/app/agent", "Agent module"))
    checks.append(check_dir("backend/app/api", "API routes"))
    checks.append(check_dir("backend/app/core", "Core module"))
    checks.append(check_dir("backend/app/models", "Models"))
    checks.append(check_dir("backend/app/tools", "Tools"))
    checks.append(check_dir("backend/app/services", "Services"))
    checks.append(check_dir("backend/tests", "Tests"))
    checks.append(check_file("backend/requirements.txt", "Requirements"))
    checks.append(check_file("backend/Dockerfile", "Backend Dockerfile"))
    print()
    
    # Agent files
    print("🤖 Agent Implementation")
    checks.append(check_file("backend/app/agent/graph.py", "Agent graph"))
    checks.append(check_file("backend/app/agent/nodes.py", "Agent nodes"))
    checks.append(check_file("backend/app/agent/state.py", "Agent state"))
    checks.append(check_file("backend/app/agent/llm.py", "LLM provider"))
    print()
    
    # API routes
    print("🌐 API Routes")
    checks.append(check_file("backend/app/api/auth.py", "Auth routes"))
    checks.append(check_file("backend/app/api/agent.py", "Agent routes"))
    checks.append(check_file("backend/app/api/listings.py", "Listings routes"))
    checks.append(check_file("backend/app/api/runs.py", "Runs routes"))
    checks.append(check_file("backend/app/api/preferences.py", "Preferences routes"))
    print()
    
    # Tools
    print("🔧 Agent Tools")
    checks.append(check_file("backend/app/tools/search_listings.py", "Search tool"))
    checks.append(check_file("backend/app/tools/safety_score.py", "Safety score tool"))
    checks.append(check_file("backend/app/tools/detect_scam.py", "Scam detection tool"))
    checks.append(check_file("backend/app/tools/calc_commute.py", "Commute tool"))
    checks.append(check_file("backend/app/tools/rent_fairness.py", "Rent fairness tool"))
    checks.append(check_file("backend/app/tools/landlord_message.py", "Message tool"))
    checks.append(check_file("backend/app/tools/user_preference.py", "Preference tool"))
    print()
    
    # Models
    print("💾 Database Models")
    checks.append(check_file("backend/app/models/user.py", "User model"))
    checks.append(check_file("backend/app/models/listing.py", "Listing model"))
    checks.append(check_file("backend/app/models/agent_run.py", "AgentRun model"))
    checks.append(check_file("backend/app/models/user_preference.py", "Preference model"))
    print()
    
    # Tests
    print("🧪 Tests")
    checks.append(check_file("backend/tests/test_tools.py", "Tool tests"))
    checks.append(check_file("backend/tests/test_agent.py", "Agent tests"))
    checks.append(check_file("backend/tests/test_api.py", "API tests"))
    checks.append(check_file("backend/tests/conftest.py", "Test fixtures"))
    checks.append(check_file("backend/pytest.ini", "Pytest config"))
    print()
    
    # Scripts
    print("📜 Scripts")
    checks.append(check_file("backend/app/scripts/seed_data.py", "Seed script"))
    checks.append(check_dir("backend/alembic", "Alembic"))
    checks.append(check_file("backend/alembic.ini", "Alembic config"))
    print()
    
    # Frontend
    print("⚛️  Frontend Structure")
    checks.append(check_dir("frontend", "Frontend directory"))
    checks.append(check_dir("frontend/src", "Src directory"))
    checks.append(check_dir("frontend/src/app", "App directory"))
    checks.append(check_dir("frontend/src/components", "Components"))
    checks.append(check_dir("frontend/src/lib", "Lib"))
    checks.append(check_file("frontend/package.json", "Package.json"))
    checks.append(check_file("frontend/Dockerfile", "Frontend Dockerfile"))
    checks.append(check_file("frontend/next.config.js", "Next config"))
    checks.append(check_file("frontend/tailwind.config.js", "Tailwind config"))
    print()
    
    # Frontend files
    print("📱 Frontend Files")
    checks.append(check_file("frontend/src/app/layout.tsx", "Layout"))
    checks.append(check_file("frontend/src/app/page.tsx", "Home page"))
    checks.append(check_file("frontend/src/app/globals.css", "Global CSS"))
    checks.append(check_file("frontend/src/components/AgentInterface.tsx", "Agent interface"))
    checks.append(check_file("frontend/src/components/ListingCard.tsx", "Listing card"))
    checks.append(check_file("frontend/src/components/AgentTrace.tsx", "Agent trace"))
    checks.append(check_file("frontend/src/lib/api.ts", "API client"))
    checks.append(check_file("frontend/src/types/index.ts", "TypeScript types"))
    print()
    
    # Evaluation
    print("📊 Evaluation")
    checks.append(check_dir("evals", "Evals directory"))
    checks.append(check_file("evals/run_evals.py", "Evaluation runner"))
    print()
    
    # Summary
    print("=" * 70)
    passed = sum(checks)
    total = len(checks)
    percentage = (passed / total) * 100
    
    print(f"✅ Passed: {passed}/{total} ({percentage:.1f}%)")
    
    if percentage == 100:
        print("🎉 ALL CHECKS PASSED! Project is complete.")
    elif percentage >= 95:
        print("✨ Nearly complete! Minor files may be missing.")
    elif percentage >= 80:
        print("⚠️  Most files present, but some are missing.")
    else:
        print("❌ Many files are missing. Please review the structure.")
    
    print("=" * 70)
    print()
    print("Next steps:")
    print("1. Run: docker-compose up --build")
    print("2. Seed: docker-compose exec api python -m app.scripts.seed_data")
    print("3. Visit: http://localhost:3000")
    print()

if __name__ == "__main__":
    main()
