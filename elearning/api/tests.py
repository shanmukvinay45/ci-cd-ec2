from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .serializers import UserCreateSerializer, UserSerializer
from .models import Course, CourseCategory, Module


class UserCreationAPITest(APITestCase):
    def setUp(self):
        self.register_url = reverse('user-register')
        self.valid_user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
            'password2': 'testpass123',
            'first_name': 'Test',
            'last_name': 'User'
        }

    def test_user_creation_success(self):
        """Test successful user creation"""
        response = self.client.post(self.register_url, self.valid_user_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check if user was created in database
        user = User.objects.get(username='testuser')
        self.assertEqual(user.email, 'test@example.com')
        self.assertEqual(user.first_name, 'Test')
        self.assertEqual(user.last_name, 'User')
        
        # Check if password was properly hashed
        self.assertTrue(user.check_password('testpass123'))
        
        # Check response data
        self.assertIn('id', response.data)
        self.assertIn('username', response.data)
        self.assertNotIn('password', response.data)

    def test_user_creation_password_mismatch(self):
        """Test user creation with mismatched passwords"""
        invalid_data = self.valid_user_data.copy()
        invalid_data['password2'] = 'differentpassword'
        
        response = self.client.post(self.register_url, invalid_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', response.data)

    def test_user_creation_duplicate_username(self):
        """Test user creation with existing username"""
        # Create a user first
        User.objects.create_user(username='testuser', email='existing@example.com')
        
        response = self.client.post(self.register_url, self.valid_user_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('username', response.data)

    def test_user_creation_duplicate_email(self):
        """Test user creation with existing email"""
        # Create a user first
        User.objects.create_user(username='existinguser', email='test@example.com')
        
        response = self.client.post(self.register_url, self.valid_user_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)

    def test_user_creation_missing_required_fields(self):
        """Test user creation with missing required fields"""
        incomplete_data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        
        response = self.client.post(self.register_url, incomplete_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)
        self.assertIn('password2', response.data)

    def test_user_creation_weak_password(self):
        """Test user creation with weak password"""
        weak_password_data = self.valid_user_data.copy()
        weak_password_data['password'] = '123'
        weak_password_data['password2'] = '123'
        
        response = self.client.post(self.register_url, weak_password_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', response.data)


class ModuleAPITest(APITestCase):
    def setUp(self):
        # Create test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Create test category
        self.category = CourseCategory.objects.create(
            name='Test Category',
            description='Test category description'
        )
        
        # Create test course
        self.course = Course.objects.create(
            instructor=self.user,
            title='Test Course',
            slug='test-course',
            description='Test course description',
            category=self.category,
            level='beginner',
            price=0.00,
            published=True
        )
        
        # Create test module data
        self.valid_module_data = {
            'course': self.course.id,
            'title': 'Test Module',
            'order': 1
        }

    def test_module_creation_success(self):
        """Test successful module creation"""
        response = self.client.post(reverse('module-list'), self.valid_module_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check if module was created in database
        module = Module.objects.get(title='Test Module')
        self.assertEqual(module.course, self.course)
        self.assertEqual(module.order, 1)
        
        # Check response data
        self.assertIn('id', response.data)
        self.assertIn('course', response.data)
        self.assertIn('course_title', response.data)
        self.assertEqual(response.data['course_title'], 'Test Course')

    def test_available_courses_endpoint(self):
        """Test the available_courses endpoint"""
        response = self.client.get(reverse('module-available-courses'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check if course is in the list
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Test Course')
        self.assertEqual(response.data[0]['id'], self.course.id)


class UserSerializerTest(TestCase):
    def test_user_create_serializer_validation(self):
        """Test UserCreateSerializer validation"""
        valid_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
            'password2': 'testpass123',
            'first_name': 'Test',
            'last_name': 'User'
        }
        
        serializer = UserCreateSerializer(data=valid_data)
        self.assertTrue(serializer.is_valid())
        
        # Test password mismatch
        invalid_data = valid_data.copy()
        invalid_data['password2'] = 'different'
        serializer = UserCreateSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('password', serializer.errors)

    def test_user_serializer_full_name(self):
        """Test UserSerializer full_name method"""
        user = User.objects.create_user(
            username='testuser',
            first_name='John',
            last_name='Doe'
        )
        
        serializer = UserSerializer(user)
        self.assertEqual(serializer.data['full_name'], 'John Doe')
        
        # Test with missing names
        user.first_name = ''
        user.last_name = ''
        user.save()
        
        serializer = UserSerializer(user)
        self.assertEqual(serializer.data['full_name'], '')
