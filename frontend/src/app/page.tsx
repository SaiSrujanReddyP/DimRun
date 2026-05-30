'use client'

import Link from 'next/link'
import { SignInButton, SignUpButton, useUser } from '@clerk/nextjs'
import { useRouter } from 'next/navigation'
import { useEffect } from 'react'
import ThemeToggle from '@/components/ThemeToggle'

export default function LandingPage() {
  const { isSignedIn, isLoaded } = useUser()
  const router = useRouter()

  useEffect(() => {
    if (isLoaded && isSignedIn) {
      router.push('/dashboard')
    }
  }, [isSignedIn, isLoaded, router])

  return (
    <div className="min-h-screen bg-white dark:bg-gray-950 text-gray-900 dark:text-gray-100">
      {/* Header */}
      <header className="bg-white dark:bg-gray-900 w-full top-0 sticky border-b border-gray-200 dark:border-gray-800 z-50">
        <div className="flex justify-between items-center px-4 md:px-8 h-16 w-full max-w-7xl mx-auto">
          <div className="flex items-center gap-2 cursor-pointer">
            <svg className="w-6 h-6 text-gray-900 dark:text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 5a1 1 0 011-1h4a1 1 0 011 1v7a1 1 0 01-1 1H5a1 1 0 01-1-1V5zM14 5a1 1 0 011-1h4a1 1 0 011 1v7a1 1 0 01-1 1h-4a1 1 0 01-1-1V5zM4 16a1 1 0 011-1h4a1 1 0 011 1v3a1 1 0 01-1 1H5a1 1 0 01-1-1v-3zM14 16a1 1 0 011-1h4a1 1 0 011 1v3a1 1 0 01-1 1h-4a1 1 0 01-1-1v-3z" />
            </svg>
            <span className="text-xl font-bold text-gray-900 dark:text-white tracking-tight">DIM Run</span>
          </div>
          <div className="flex items-center gap-4">
            <ThemeToggle />
              {!isSignedIn && (
                <>
                  <SignInButton mode="modal">
                    <button className="px-4 py-2 text-sm font-medium text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white transition-colors">
                      Sign In
                    </button>
                  </SignInButton>
                  <SignUpButton mode="modal">
                    <button className="px-4 py-2 text-sm font-medium bg-gray-900 dark:bg-white text-white dark:text-gray-900 rounded hover:bg-gray-800 dark:hover:bg-gray-100 transition-colors">
                      Get Started
                    </button>
                  </SignUpButton>
                </>
              )}
          </div>
        </div>
      </header>

      <main className="min-h-screen">
        {/* Hero Section */}
        <section className="py-12 md:py-16 px-4 border-b border-gray-200 dark:border-gray-800">
          <div className="max-w-7xl mx-auto">
            <div className="inline-flex items-center gap-2 px-3 py-1.5 bg-gray-100 dark:bg-gray-900 border border-gray-300 dark:border-gray-800 rounded mb-6">
              <span className="w-2 h-2 rounded-full bg-gray-900 dark:bg-white animate-pulse"></span>
              <span className="text-xs font-medium text-gray-600 dark:text-gray-400 uppercase tracking-widest">System Operational</span>
            </div>
            <h1 className="text-4xl md:text-5xl font-bold text-gray-900 dark:text-white mb-4 tracking-tight">
              Engineered for High-Density Image Processing
            </h1>
            <p className="text-gray-600 dark:text-gray-400 max-w-2xl text-lg mb-8">
              Scale your photogrammetry and image matching workflows with industrial-grade infrastructure. Built for speed, precision, and enterprise security.
            </p>
            <div className="flex flex-wrap gap-4">
              <SignUpButton mode="modal">
                <button className="px-6 py-3 bg-gray-900 dark:bg-white text-white dark:text-gray-900 rounded font-medium hover:bg-gray-800 dark:hover:bg-gray-100 transition-colors">
                  Start Processing
                </button>
              </SignUpButton>
              <Link href="/dashboard">
                <button className="px-6 py-3 border border-gray-300 dark:border-gray-700 text-gray-900 dark:text-white rounded font-medium hover:bg-gray-100 dark:hover:bg-gray-900 transition-colors">
                  View Dashboard
                </button>
              </Link>
            </div>
          </div>
        </section>

        {/* Features Grid */}
        <section className="py-12 md:py-16 px-4">
          <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-12 gap-4">
            {/* Large Feature: GPU-Accelerated */}
            <div className="md:col-span-8 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg p-6 md:p-8 flex flex-col justify-between min-h-[320px] relative overflow-hidden group">
              <div className="relative z-10">
                <div className="mb-6">
                  <svg className="w-10 h-10 text-gray-900 dark:text-white" fill="currentColor" viewBox="0 0 24 24">
                    <path d="M20 18c1.1 0 1.99-.9 1.99-2L22 6c0-1.1-.9-2-2-2H4c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2H0v2h24v-2h-4zM4 6h16v10H4V6z"/>
                  </svg>
                </div>
                <h3 className="text-2xl font-semibold text-gray-900 dark:text-white mb-4">GPU-Accelerated Processing</h3>
                <p className="text-gray-600 dark:text-gray-400 max-w-md">
                  Utilize massive parallelization via NVIDIA H100 and A100 clusters. Reduce matching time from hours to minutes with direct hardware access and zero-copy data transfer protocols.
                </p>
              </div>
              <div className="mt-6 flex flex-wrap gap-2">
                <div className="px-3 py-1.5 border border-gray-300 dark:border-gray-800 bg-gray-50 dark:bg-gray-950 rounded text-xs font-medium text-gray-900 dark:text-white">
                  CUDA v12.4
                </div>
                <div className="px-3 py-1.5 border border-gray-300 dark:border-gray-800 bg-gray-50 dark:bg-gray-950 rounded text-xs font-medium text-gray-900 dark:text-white">
                  TensorRT Optimized
                </div>
              </div>
              <div className="absolute inset-0 opacity-5 pointer-events-none group-hover:opacity-10 transition-opacity" 
                   style={{backgroundImage: 'linear-gradient(#444748 1px, transparent 1px), linear-gradient(90deg, #444748 1px, transparent 1px)', backgroundSize: '20px 20px'}}></div>
            </div>

            {/* Feature Card: Secure & Reliable */}
            <div className="md:col-span-4 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg p-6 md:p-8 flex flex-col justify-between">
              <div>
                <div className="mb-6">
                  <svg className="w-8 h-8 text-gray-900 dark:text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                  </svg>
                </div>
                <h3 className="text-2xl font-semibold text-gray-900 dark:text-white mb-4">Secure & Reliable</h3>
                <p className="text-gray-600 dark:text-gray-400">
                  End-to-end encryption for all image data. SOC2 Type II compliant environment with automated redundancy and 99.99% uptime SLA.
                </p>
              </div>
            </div>

            {/* Multiple Pipeline Options */}
            <div className="md:col-span-12 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg p-6 md:p-8">
              <div className="flex flex-col md:flex-row md:items-end justify-between mb-8 gap-4">
                <div>
                  <h3 className="text-2xl font-semibold text-gray-900 dark:text-white mb-2">Multiple Pipeline Options</h3>
                  <p className="text-gray-600 dark:text-gray-400 max-w-xl">
                    Select from state-of-the-art feature detection and matching algorithms tailored for specific terrain and object types.
                  </p>
                </div>
                <div className="text-xs font-medium text-gray-600 dark:text-gray-400 bg-gray-50 dark:bg-gray-950 px-4 py-2 border border-gray-300 dark:border-gray-800 rounded flex items-center gap-2">
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
                  </svg>
                  ACTIVE REGION: US-EAST-1
                </div>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {/* Algorithm 1 */}
                <div className="p-4 border border-gray-300 dark:border-gray-800 hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors cursor-pointer rounded">
                  <div className="flex justify-between items-start mb-4">
                    <span className="text-sm font-medium text-gray-900 dark:text-white">SIFT</span>
                    <svg className="w-5 h-5 text-gray-600 dark:text-gray-400" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    </svg>
                  </div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Scale-Invariant Feature Transform. Robust matching for complex architectural structures with high geometric accuracy.
                  </p>
                </div>

                {/* Algorithm 2 */}
                <div className="p-4 border border-gray-300 dark:border-gray-800 hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors cursor-pointer rounded bg-gray-100/50 dark:bg-gray-800/20">
                  <div className="flex justify-between items-start mb-4">
                    <span className="text-sm font-medium text-gray-900 dark:text-white">SuperPoint</span>
                    <svg className="w-5 h-5 text-gray-600 dark:text-gray-400" fill="currentColor" viewBox="0 0 20 20">
                      <path d="M11 3a1 1 0 10-2 0v1a1 1 0 102 0V3zM15.657 5.757a1 1 0 00-1.414-1.414l-.707.707a1 1 0 001.414 1.414l.707-.707zM18 10a1 1 0 01-1 1h-1a1 1 0 110-2h1a1 1 0 011 1zM5.05 6.464A1 1 0 106.464 5.05l-.707-.707a1 1 0 00-1.414 1.414l.707.707zM5 10a1 1 0 01-1 1H3a1 1 0 110-2h1a1 1 0 011 1zM8 16v-1h4v1a2 2 0 11-4 0zM12 14c.015-.34.208-.646.477-.859a4 4 0 10-4.954 0c.27.213.462.519.476.859h4.002z" />
                    </svg>
                  </div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Self-supervised interest point detection. Optimized for low-light conditions and repetitive patterns in urban environments.
                  </p>
                </div>

                {/* Algorithm 3 */}
                <div className="p-4 border border-gray-300 dark:border-gray-800 hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors cursor-pointer rounded">
                  <div className="flex justify-between items-start mb-4">
                    <span className="text-sm font-medium text-gray-900 dark:text-white">LightGlue</span>
                    <svg className="w-5 h-5 text-gray-600 dark:text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                    </svg>
                  </div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Deep matcher for local features. High efficiency and fast inference times for real-time visualization pipelines.
                  </p>
                </div>
              </div>
            </div>

            {/* Code Integration */}
            <div className="md:col-span-12 bg-gray-100 dark:bg-black border border-gray-300 dark:border-gray-800 rounded-lg p-6 md:p-8 relative overflow-hidden">
              <div className="relative z-10 flex flex-col md:flex-row gap-8">
                <div className="md:w-1/3">
                  <h3 className="text-2xl font-semibold text-gray-900 dark:text-white mb-4">Dev-First Integration</h3>
                  <p className="text-gray-600 dark:text-gray-400 mb-6">
                    Simple gRPC and REST APIs. Integrate into your existing CI/CD pipelines with our official SDKs.
                  </p>
                </div>
                <div className="md:w-2/3 bg-white dark:bg-gray-900 border border-gray-300 dark:border-gray-800 rounded p-4 text-xs overflow-x-auto">
                  <pre className="text-gray-700 dark:text-gray-400 font-mono">
                    <code>
                      <span className="text-gray-900 dark:text-white">import</span> dim_pipeline{'\n'}
                      {'\n'}
                      runner = dim_pipeline.Runner(gpu_mode=<span className="text-gray-900 dark:text-white">True</span>){'\n'}
                      runner.configure({'\n'}
                      {'    '}pipeline=<span className="text-gray-900 dark:text-white">"superpoint_lightglue"</span>,{'\n'}
                      {'    '}precision=<span className="text-gray-900 dark:text-white">"fp16"</span>{'\n'}
                      ){'\n'}
                      {'\n'}
                      result = runner.process_batch(<span className="text-gray-900 dark:text-white">"input/dataset_01"</span>){'\n'}
                      <span className="text-gray-900 dark:text-white">print</span>(f<span className="text-gray-900 dark:text-white">"Matches generated: {'{'}result.total_matches{'}'}"</span>)
                    </code>
                  </pre>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="bg-white dark:bg-gray-900 w-full border-t border-gray-200 dark:border-gray-800 mt-12">
        <div className="flex flex-col md:flex-row justify-between items-center py-8 px-4 md:px-8 w-full max-w-7xl mx-auto gap-4">
          <div className="flex flex-col items-center md:items-start gap-1">
            <span className="text-sm font-bold text-gray-900 dark:text-white tracking-tight">DIM Run</span>
          </div>
          <nav className="flex flex-wrap justify-center gap-6">
            <Link href="/dashboard" className="text-xs text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white transition-colors">
              Dashboard
            </Link>
            <a href="#" className="text-xs text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white transition-colors">
              GPU Status
            </a>
            <a href="#" className="text-xs text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white transition-colors">
              Support
            </a>
            <a href="#" className="text-xs text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white transition-colors">
              Privacy
            </a>
          </nav>
        </div>
      </footer>
    </div>
  )
}
