export default function PrivacyPage() {
  return (
    <div className="min-h-screen bg-white p-8 max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">Privacy Policy</h1>
      <div className="prose text-gray-600">
        <p className="mb-4">Last updated: {new Date().toLocaleDateString()}</p>
        
        <h2 className="text-xl font-semibold text-gray-900 mt-6 mb-4">1. Information We Collect</h2>
        <p className="mb-4">
          We collect information you provide directly to us, such as when you create an account, deploy a project, or communicate with us. This may include your name, email address, payment information, and source code.
        </p>

        <h2 className="text-xl font-semibold text-gray-900 mt-6 mb-4">2. How We Use Your Information</h2>
        <p className="mb-4">
          We use the information we collect to operate, maintain, and improve our services, such as analyzing your code for deployment configuration and managing your hosting resources.
        </p>

        <h2 className="text-xl font-semibold text-gray-900 mt-6 mb-4">3. Data Security</h2>
        <p className="mb-4">
          We implement appropriate technical and organizational measures to protect the security of your personal information and source code.
        </p>
      </div>
    </div>
  );
}

