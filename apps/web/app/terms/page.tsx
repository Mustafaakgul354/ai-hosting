export default function TermsPage() {
  return (
    <div className="min-h-screen bg-white p-8 max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">Terms of Service</h1>
      <div className="prose text-gray-600">
        <p className="mb-4">Last updated: {new Date().toLocaleDateString()}</p>
        
        <h2 className="text-xl font-semibold text-gray-900 mt-6 mb-4">1. Acceptance of Terms</h2>
        <p className="mb-4">
          By accessing or using our AI Hosting Platform, you agree to be bound by these Terms of Service and all applicable laws and regulations.
        </p>

        <h2 className="text-xl font-semibold text-gray-900 mt-6 mb-4">2. Use License</h2>
        <p className="mb-4">
          Permission is granted to temporarily download one copy of the materials (information or software) on AI Hosting Platform for personal, non-commercial transitory viewing only.
        </p>

        <h2 className="text-xl font-semibold text-gray-900 mt-6 mb-4">3. Service Availability</h2>
        <p className="mb-4">
          We strive to keep the service available 24/7 but cannot guarantee uninterrupted access. We reserve the right to modify or discontinue the service at any time.
        </p>

        <h2 className="text-xl font-semibold text-gray-900 mt-6 mb-4">4. User Content</h2>
        <p className="mb-4">
          You retain all rights to the code and content you deploy to our platform. You grant us a license to host and serve this content as requested by you.
        </p>
      </div>
    </div>
  );
}

