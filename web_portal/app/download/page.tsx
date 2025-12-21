import { getServerSession } from "next-auth/next";
import { authOptions } from "../api/auth/[...nextauth]/route";
import Link from "next/link";
import { redirect } from "next/navigation";

export default async function DownloadPage() {
    const session = await getServerSession(authOptions);

    if (!session) {
        redirect("/api/auth/signin?callbackUrl=/download");
    }

    return (
        <div className="min-h-screen bg-black text-white flex flex-col items-center justify-center p-10">
            <div className="max-w-2xl text-center">
                <h1 className="text-4xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-green-400 to-blue-500 mb-6">
                    Download Stock Aura
                </h1>
                <p className="text-xl text-gray-300 mb-10">
                    Welcome, <span className="text-white font-bold">{session.user?.name}</span>.
                    You have access to the High-Precision Investment Agent.
                </p>

                <div className="bg-gray-900 p-8 rounded-2xl border border-gray-800">
                    <div className="mb-4">
                        <span className="text-gray-500 text-sm">Version 3.0 (Windows)</span>
                    </div>
                    <a href="/StockAura_Setup.exe" download className="px-10 py-4 bg-white text-black font-bold rounded-full hover:scale-105 transition shadow-[0_0_20px_rgba(255,255,255,0.3)] inline-block">
                        Download Installer (.exe)
                    </a>
                    <p className="mt-4 text-sm text-gray-500">
                        MD5: 7a8b9c... | Size: 45MB
                    </p>
                </div>

                <div className="mt-10">
                    <Link href="/dashboard" className="text-gray-400 hover:text-white underline">
                        Go to Dashboard
                    </Link>
                </div>
            </div>
        </div>
    );
}
