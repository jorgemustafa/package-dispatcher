import pytest
import os
import tempfile
from app import app, db
from models import Package


@pytest.fixture
def client():
    """Create a test client with a temporary database"""
    # Create a temporary database file
    db_fd, app.config['DATABASE'] = tempfile.mkstemp()
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{app.config["DATABASE"]}'
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

    # Clean up
    os.close(db_fd)
    os.unlink(app.config['DATABASE'])


@pytest.fixture
def app_context():
    """Create an application context for database operations"""
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


class TestPackageClassification:
    """Test the package classification logic"""

    def test_standard_package(self):
        """Test classification of standard packages"""
        from routes import classify_package

        # Small package - should be STANDARD
        result = classify_package(10, 10, 10, 5)
        assert result['classification'] == 'STANDARD'
        assert result['is_bulky'] == False
        assert result['is_heavy'] == False
        assert result['volume'] == 1000
        assert 'neither bulky nor heavy' in result['reason']

    def test_bulky_package_by_volume(self):
        """Test package classified as bulky due to volume"""
        from routes import classify_package

        # Large volume package - should be SPECIAL
        result = classify_package(100, 100, 100, 5)  # Volume = 1,000,000
        assert result['classification'] == 'SPECIAL'
        assert result['is_bulky'] == True
        assert result['is_heavy'] == False
        assert result['volume'] == 1000000
        assert 'bulky but not heavy' in result['reason']

    def test_bulky_package_by_dimension(self):
        """Test package classified as bulky due to large dimension"""
        from routes import classify_package

        # Large dimension package - should be SPECIAL
        result = classify_package(150, 10, 10, 5)  # Width = 150cm
        assert result['classification'] == 'SPECIAL'
        assert result['is_bulky'] == True
        assert result['is_heavy'] == False
        assert result['volume'] == 15000
        assert 'bulky but not heavy' in result['reason']

    def test_heavy_package(self):
        """Test package classified as heavy"""
        from routes import classify_package

        # Heavy package - should be SPECIAL
        result = classify_package(10, 10, 10, 25)  # Mass = 25kg
        assert result['classification'] == 'SPECIAL'
        assert result['is_bulky'] == False
        assert result['is_heavy'] == True
        assert result['volume'] == 1000
        assert 'heavy but not bulky' in result['reason']

    def test_rejected_package(self):
        """Test package classified as rejected (both bulky and heavy)"""
        from routes import classify_package

        # Both bulky and heavy - should be REJECTED
        result = classify_package(200, 10, 10, 25)  # Width=200cm, Mass=25kg
        assert result['classification'] == 'REJECTED'
        assert result['is_bulky'] == True
        assert result['is_heavy'] == True
        assert result['volume'] == 20000
        assert 'both bulky and heavy' in result['reason']

    def test_boundary_conditions(self):
        """Test edge cases at classification boundaries"""
        from routes import classify_package

        # Just under bulky volume threshold
        result = classify_package(99, 99, 99, 5)  # Volume = 970,299
        assert result['classification'] == 'STANDARD'
        assert result['is_bulky'] == False

        # Just at bulky volume threshold
        result = classify_package(100, 100, 100, 5)  # Volume = 1,000,000
        assert result['classification'] == 'SPECIAL'
        assert result['is_bulky'] == True

        # Just under dimension threshold
        result = classify_package(149, 10, 10, 5)
        assert result['classification'] == 'STANDARD'
        assert result['is_bulky'] == False

        # Just at dimension threshold
        result = classify_package(150, 10, 10, 5)
        assert result['classification'] == 'SPECIAL'
        assert result['is_bulky'] == True

        # Just under heavy threshold
        result = classify_package(10, 10, 10, 19.9)
        assert result['classification'] == 'STANDARD'
        assert result['is_heavy'] == False

        # Just at heavy threshold
        result = classify_package(10, 10, 10, 20)
        assert result['classification'] == 'SPECIAL'
        assert result['is_heavy'] == True


class TestWebInterface:
    """Test the web interface functionality"""

    def test_homepage_loads(self, client):
        """Test that the homepage loads successfully"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'Robotic Arm Package Sorting System' in response.data
        assert b'Package Input' in response.data
        assert b'STANDARD' in response.data
        assert b'SPECIAL' in response.data
        assert b'REJECTED' in response.data

    def test_process_standard_package(self, client):
        """Test processing a standard package through web interface"""
        response = client.post('/process_package', data={
            'width': '10',
            'height': '10',
            'length': '10',
            'mass': '5'
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'STANDARD' in response.data
        assert b'neither bulky nor heavy' in response.data

    def test_process_special_package(self, client):
        """Test processing a special package through web interface"""
        response = client.post('/process_package', data={
            'width': '200',
            'height': '10',
            'length': '10',
            'mass': '5'
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'SPECIAL' in response.data
        assert b'bulky but not heavy' in response.data

    def test_process_rejected_package(self, client):
        """Test processing a rejected package through web interface"""
        response = client.post('/process_package', data={
            'width': '200',
            'height': '10',
            'length': '10',
            'mass': '25'
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'REJECTED' in response.data
        assert b'both bulky and heavy' in response.data

    def test_invalid_input_validation(self, client):
        """Test validation of invalid inputs"""
        # Test negative values
        response = client.post('/process_package', data={
            'width': '-10',
            'height': '10',
            'length': '10',
            'mass': '5'
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'positive numbers' in response.data or b'error' in response.data.lower()

        # Test zero values
        response = client.post('/process_package', data={
            'width': '0',
            'height': '10',
            'length': '10',
            'mass': '5'
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'positive numbers' in response.data or b'error' in response.data.lower()

        # Test non-numeric values
        response = client.post('/process_package', data={
            'width': 'abc',
            'height': '10',
            'length': '10',
            'mass': '5'
        }, follow_redirects=True)

        assert response.status_code == 200
        assert b'valid numeric' in response.data or b'error' in response.data.lower()

    def test_api_stats_endpoint(self, client):
        """Test the API stats endpoint"""
        # Clear any existing data first
        client.post('/clear_history')

        # Add some test packages
        client.post('/process_package', data={'width': '10', 'height': '10', 'length': '10', 'mass': '5'})
        client.post('/process_package', data={'width': '200', 'height': '10', 'length': '10', 'mass': '5'})
        client.post('/process_package', data={'width': '200', 'height': '10', 'length': '10', 'mass': '25'})

        response = client.get('/api/stats')
        assert response.status_code == 200

        data = response.get_json()
        assert 'standard' in data
        assert 'special' in data
        assert 'rejected' in data
        assert 'total' in data
        assert data['standard'] == 1
        assert data['special'] == 1
        assert data['rejected'] == 1
        assert data['total'] == 3

    def test_clear_history(self, client):
        """Test clearing package history"""
        # Add a test package
        client.post('/process_package', data={'width': '10', 'height': '10', 'length': '10', 'mass': '5'})

        # Verify package was added
        response = client.get('/api/stats')
        data = response.get_json()
        assert data['total'] > 0

        # Clear history
        response = client.post('/clear_history', follow_redirects=True)
        assert response.status_code == 200
        assert b'cleared successfully' in response.data or b'success' in response.data.lower()

        # Verify history was cleared
        response = client.get('/api/stats')
        data = response.get_json()
        assert data['total'] == 0


class TestDatabaseOperations:
    """Test database operations"""

    def test_package_model_creation(self, app_context):
        """Test creating and saving package models"""
        package = Package(
            width=10.0,
            height=10.0,
            length=10.0,
            mass=5.0,
            volume=1000.0,
            classification='STANDARD',
            is_bulky=False,
            is_heavy=False,
            reason='Package is neither bulky nor heavy'
        )

        db.session.add(package)
        db.session.commit()

        # Verify package was saved
        saved_package = Package.query.first()
        assert saved_package is not None
        assert saved_package.width == 10.0
        assert saved_package.classification == 'STANDARD'
        assert saved_package.created_at is not None

    def test_package_model_properties(self, app_context):
        """Test package model properties and formatting"""
        package = Package(
            width=10.5,
            height=20.3,
            length=30.7,
            mass=15.25,
            volume=6532.575,
            classification='STANDARD',
            is_bulky=False,
            is_heavy=False,
            reason='Test package'
        )

        assert package.dimensions_str == "10.5 × 20.3 × 30.7 cm"
        assert package.volume_formatted == "6,533 cm³"
        assert package.mass_formatted == "15.25 kg"

    def test_multiple_packages_statistics(self, app_context):
        """Test statistics with multiple packages"""
        packages = [
            Package(width=10, height=10, length=10, mass=5, volume=1000,
                    classification='STANDARD', is_bulky=False, is_heavy=False, reason='Standard'),
            Package(width=200, height=10, length=10, mass=5, volume=20000,
                    classification='SPECIAL', is_bulky=True, is_heavy=False, reason='Bulky'),
            Package(width=10, height=10, length=10, mass=25, volume=1000,
                    classification='SPECIAL', is_bulky=False, is_heavy=True, reason='Heavy'),
            Package(width=200, height=10, length=10, mass=25, volume=20000,
                    classification='REJECTED', is_bulky=True, is_heavy=True, reason='Both'),
        ]

        for package in packages:
            db.session.add(package)
        db.session.commit()

        # Test counts
        standard_count = Package.query.filter_by(classification='STANDARD').count()
        special_count = Package.query.filter_by(classification='SPECIAL').count()
        rejected_count = Package.query.filter_by(classification='REJECTED').count()

        assert standard_count == 1
        assert special_count == 2
        assert rejected_count == 1


class TestPerformanceAndEdgeCases:
    """Test performance and edge cases"""

    def test_large_dimension_values(self):
        """Test handling of very large dimension values"""
        from routes import classify_package

        # Test with very large dimensions
        result = classify_package(10000, 1, 1, 1)
        assert result['classification'] == 'SPECIAL'
        assert result['is_bulky'] == True

        # Test with very large volume
        result = classify_package(1000, 1000, 1000, 1)
        assert result['classification'] == 'SPECIAL'
        assert result['is_bulky'] == True
        assert result['volume'] == 1000000000

    def test_decimal_precision(self):
        """Test handling of decimal values"""
        from routes import classify_package

        # Test with precise decimal values
        result = classify_package(149.99, 10.01, 10.01, 19.99)
        assert result['classification'] == 'STANDARD'

        result = classify_package(150.01, 10.01, 10.01, 20.01)
        assert result['classification'] == 'REJECTED'

    def test_concurrent_package_processing(self, client):
        """Test processing multiple packages in quick succession"""
        # Clear any existing data first
        client.post('/clear_history')

        packages = [
            {'width': '10', 'height': '10', 'length': '10', 'mass': '5'},
            {'width': '200', 'height': '10', 'length': '10', 'mass': '5'},
            {'width': '10', 'height': '10', 'length': '10', 'mass': '25'},
            {'width': '200', 'height': '10', 'length': '10', 'mass': '25'},
        ]

        for package_data in packages:
            response = client.post('/process_package', data=package_data)
            assert response.status_code == 302  # Redirect after successful processing

        # Verify all packages were processed
        response = client.get('/api/stats')
        data = response.get_json()
        assert data['total'] == 4
        assert data['standard'] == 1
        assert data['special'] == 2
        assert data['rejected'] == 1


if __name__ == '__main__':
    pytest.main(['-v', 'test_app.py'])