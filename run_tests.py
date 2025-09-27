#!/usr/bin/env python3
"""
Test runner with clear pass/fail reporting.
"""

import unittest
import sys
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def run_integration_tests():
    """Run integration tests with clear reporting."""
    print("🧪 Running Integration Tests...")
    print("=" * 50)
    
    # Discover and run tests
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromName('tests.test_integration')
    
    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped) if hasattr(result, 'skipped') else 0
    passed = total_tests - failures - errors - skipped
    
    print(f"✅ Tests Passed: {passed}")
    print(f"❌ Tests Failed: {failures}")
    print(f"🚨 Tests with Errors: {errors}")
    print(f"⏭️  Tests Skipped: {skipped}")
    print(f"📈 Total Tests: {total_tests}")
    print(f"🎯 Success Rate: {(passed/total_tests*100):.1f}%")
    
    if failures > 0:
        print(f"\n❌ FAILED TESTS:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if errors > 0:
        print(f"\n🚨 TESTS WITH ERRORS:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback.split('\\n')[-2].strip()}")
    
    print("\n" + "=" * 50)
    
    if failures == 0 and errors == 0:
        print("🎉 ALL TESTS PASSED! Your code is production-ready!")
        return True
    else:
        print("⚠️  Some tests failed. Please review the issues above.")
        return False

if __name__ == '__main__':
    success = run_integration_tests()
    sys.exit(0 if success else 1)
