#!/bin/bash

# Script to set up git and prepare for GitHub push

echo "=========================================="
echo "Setting up Git repository"
echo "=========================================="
echo ""

# Initialize git if not already done
if [ ! -d .git ]; then
    echo "1. Initializing git repository..."
    git init
    echo "   ✅ Git initialized"
else
    echo "1. Git repository already initialized"
fi

echo ""
echo "2. Checking .gitignore..."
if [ -f .gitignore ]; then
    echo "   ✅ .gitignore exists"
    echo "   Files to be ignored:"
    echo "   - All test files (*test*.py, test_*.sh)"
    echo "   - All markdown files (*.md)"
    echo "   - __pycache__ directories"
    echo "   - .env files"
else
    echo "   ⚠️  .gitignore not found"
fi

echo ""
echo "3. Files that will be committed:"
echo ""
git status --short 2>/dev/null | head -20 || echo "   (Run 'git add .' first to see files)"

echo ""
echo "=========================================="
echo "Next Steps:"
echo "=========================================="
echo ""
echo "1. Add all files:"
echo "   git add ."
echo ""
echo "2. Check what will be committed:"
echo "   git status"
echo ""
echo "3. Commit:"
echo "   git commit -m 'Initial commit: Online Exam Platform Backend'"
echo ""
echo "4. Add your GitHub repository:"
echo "   git remote add origin <YOUR_GITHUB_REPO_URL>"
echo ""
echo "5. Push to GitHub:"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "=========================================="

