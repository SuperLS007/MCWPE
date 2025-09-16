#!/usr/bin/env python3
"""
Unit tests for URL parser module
"""

import unittest
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from url_parser import URLParser


class TestURLParser(unittest.TestCase):
    """Test cases for URLParser class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.parser = URLParser()
    
    def test_opensea_url_parsing(self):
        """Test OpenSea URL parsing"""
        url = "https://opensea.io/0x1234567890123456789012345678901234567890"
        address = self.parser.extract_wallet_address(url)
        self.assertEqual(address, "0x1234567890123456789012345678901234567890")
    
    def test_rarible_url_parsing(self):
        """Test Rarible URL parsing"""
        url = "https://rarible.com/user/0xabcdefabcdefabcdefabcdefabcdefabcdefabcd"
        address = self.parser.extract_wallet_address(url)
        self.assertEqual(address, "0xabcdefabcdefabcdefabcdefabcdefabcdefabcd")
    
    def test_invalid_url(self):
        """Test invalid URL handling"""
        url = "https://example.com/invalid"
        address = self.parser.extract_wallet_address(url)
        self.assertIsNone(address)
    
    def test_invalid_address_format(self):
        """Test invalid address format"""
        url = "https://opensea.io/0x123"  # Too short
        address = self.parser.extract_wallet_address(url)
        self.assertIsNone(address)
    
    def test_case_insensitive_parsing(self):
        """Test case insensitive address parsing"""
        url = "https://opensea.io/0xABCDEFABCDEFABCDEFABCDEFABCDEFABCDEFABCD"
        address = self.parser.extract_wallet_address(url)
        self.assertEqual(address.lower(), "0xabcdefabcdefabcdefabcdefabcdefabcdefabcd")


if __name__ == '__main__':
    unittest.main()