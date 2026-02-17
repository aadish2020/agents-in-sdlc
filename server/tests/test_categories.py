import unittest
import json
from typing import Dict, Any
from flask import Flask, Response
from models import Category, db
from routes.categories import categories_bp

class TestCategoriesRoutes(unittest.TestCase):
    # Test data
    TEST_DATA: Dict[str, Any] = {
        "categories": [
            {"name": "Strategy", "description": "Strategic planning and decision making games"},
            {"name": "Card Game", "description": "Card-based gameplay mechanics"}
        ]
    }
    
    # API paths
    CATEGORIES_API_PATH: str = '/api/categories'

    def setUp(self) -> None:
        """Set up test database and seed data"""
        # Create a fresh Flask app for testing
        self.app = Flask(__name__)
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        # Register the categories blueprint
        self.app.register_blueprint(categories_bp)
        
        # Initialize the test client
        self.client = self.app.test_client()
        
        # Initialize in-memory database for testing
        db.init_app(self.app)
        
        # Create tables and seed data
        with self.app.app_context():
            db.create_all()
            self._seed_test_data()

    def tearDown(self) -> None:
        """Clean up test database and ensure proper connection closure"""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

    def _seed_test_data(self) -> None:
        """Helper method to seed test data"""
        categories = [
            Category(**category_data) for category_data in self.TEST_DATA["categories"]
        ]
        db.session.add_all(categories)
        db.session.commit()

    def _get_response_data(self, response: Response) -> Any:
        """Helper method to parse response data"""
        return json.loads(response.data)

    def test_get_categories_success(self) -> None:
        """Test successful retrieval of multiple categories"""
        # Act
        response = self.client.get(self.CATEGORIES_API_PATH)
        data = self._get_response_data(response)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), len(self.TEST_DATA["categories"]))
        
        # Verify first category
        self.assertEqual(data[0]['name'], self.TEST_DATA["categories"][0]["name"])

    def test_get_categories_structure(self) -> None:
        """Test the response structure for categories"""
        # Act
        response = self.client.get(self.CATEGORIES_API_PATH)
        data = self._get_response_data(response)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(data, list)
        
        required_fields = ['id', 'name', 'description', 'game_count']
        for field in required_fields:
            self.assertIn(field, data[0])

    def test_get_category_by_id_success(self) -> None:
        """Test successful retrieval of a single category by ID"""
        # Get the first category's ID from the list endpoint
        response = self.client.get(self.CATEGORIES_API_PATH)
        categories = self._get_response_data(response)
        category_id = categories[0]['id']
        
        # Act
        response = self.client.get(f'{self.CATEGORIES_API_PATH}/{category_id}')
        data = self._get_response_data(response)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data['name'], self.TEST_DATA["categories"][0]["name"])

    def test_get_category_by_id_not_found(self) -> None:
        """Test retrieval of a non-existent category by ID"""
        # Act
        response = self.client.get(f'{self.CATEGORIES_API_PATH}/999')
        data = self._get_response_data(response)
        
        # Assert
        self.assertEqual(response.status_code, 404)
        self.assertEqual(data['error'], "Category not found")

    def test_get_categories_empty_database(self) -> None:
        """Test retrieval of categories when database is empty"""
        # Clear all categories from the database
        with self.app.app_context():
            db.session.query(Category).delete()
            db.session.commit()
        
        # Act
        response = self.client.get(self.CATEGORIES_API_PATH)
        data = self._get_response_data(response)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 0)

if __name__ == '__main__':
    unittest.main()
