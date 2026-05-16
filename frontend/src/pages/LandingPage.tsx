import { useNavigate } from 'react-router-dom';
import { Activity, FileText, Pill, BarChart3, Brain, Shield } from 'lucide-react';

export default function LandingPage() {
  const navigate = useNavigate();

  const features = [
    {
      icon: FileText,
      title: 'Document Intelligence',
      description: 'Extract and analyze medical documents with advanced OCR and AI',
    },
    {
      icon: Pill,
      title: 'Medication Management',
      description: 'Track medications, check drug interactions, and get reminders',
    },
    {
      icon: BarChart3,
      title: 'Health Analytics',
      description: 'Visualize trends and track your health metrics over time',
    },
    {
      icon: Brain,
      title: 'AI Insights',
      description: 'Get personalized health insights in simple, understandable language',
    },
    {
      icon: Activity,
      title: 'Risk Assessment',
      description: 'Understand health risks and receive preventive recommendations',
    },
    {
      icon: Shield,
      title: 'Secure & Private',
      description: 'Your health data is encrypted and stored securely',
    },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-white to-medical-50">
      {/* Navigation */}
      <nav className="border-b bg-white/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-2">
              <Activity className="w-8 h-8 text-primary-600" />
              <span className="text-2xl font-bold bg-gradient-to-r from-primary-600 to-medical-600 bg-clip-text text-transparent">
                MediScan AI
              </span>
            </div>
            <button
              onClick={() => navigate('/dashboard')}
              className="btn-primary"
            >
              Get Started
            </button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center">
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
            Your Personal
            <span className="block bg-gradient-to-r from-primary-600 to-medical-600 bg-clip-text text-transparent">
              Medical Intelligence
            </span>
            Platform
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
            Extract insights from medical documents, manage medications, track health metrics,
            and get AI-powered health recommendations — all in one place.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <button
              onClick={() => navigate('/dashboard')}
              className="btn-primary px-8 py-3 text-lg"
            >
              Start Free Trial
            </button>
            <button className="btn-secondary px-8 py-3 text-lg">
              Watch Demo
            </button>
          </div>
        </div>

        {/* Features Grid */}
        <div className="mt-24 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => (
            <div
              key={index}
              className="card-hover group"
            >
              <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mb-4 group-hover:bg-primary-600 transition-colors">
                <feature.icon className="w-6 h-6 text-primary-600 group-hover:text-white transition-colors" />
              </div>
              <h3 className="text-xl font-semibold mb-2">{feature.title}</h3>
              <p className="text-gray-600">{feature.description}</p>
            </div>
          ))}
        </div>

        {/* Stats Section */}
        <div className="mt-24 bg-gradient-to-r from-primary-600 to-medical-600 rounded-2xl p-12 text-white">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 text-center">
            <div>
              <div className="text-4xl font-bold mb-2">99.5%</div>
              <div className="text-primary-100">OCR Accuracy</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2">10K+</div>
              <div className="text-primary-100">Documents Processed</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2">24/7</div>
              <div className="text-primary-100">AI Assistance</div>
            </div>
          </div>
        </div>

        {/* CTA Section */}
        <div className="mt-24 text-center">
          <h2 className="text-3xl font-bold mb-4">Ready to take control of your health data?</h2>
          <p className="text-gray-600 mb-8">
            Join thousands of users managing their medical records with AI
          </p>
          <button
            onClick={() => navigate('/dashboard')}
            className="btn-primary px-8 py-3 text-lg"
          >
            Get Started Now
          </button>
        </div>
      </div>

      {/* Footer */}
      <footer className="border-t mt-24 py-12 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center text-gray-600">
            <p>&copy; 2024 MediScan AI. Built with advanced AI technology.</p>
            <p className="mt-2 text-sm">
              ⚠️ This is not a substitute for professional medical advice.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
