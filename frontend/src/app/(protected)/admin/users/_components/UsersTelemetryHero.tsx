'use client';

import React from 'react';
import { Users, ShieldCheck, HardHat, UserCheck } from 'lucide-react';

interface UsersTelemetryHeroProps {
  totalRecords: number;
  activeFilter: string;
}

export const UsersTelemetryHero: React.FC<UsersTelemetryHeroProps> = ({ 
  totalRecords, 
  activeFilter 
}) => {
  // Mock data/distributions can be replaced by explicit backend aggregation endpoints if added later
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 w-full">
      
      {/* Total Aggregation Context Card */}
      <div className="bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl p-5 flex items-center space-x-4 shadow-sm hover:shadow-md transition-shadow">
        <div className="p-3 rounded-lg bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400">
          <Users size={24} />
        </div>
        <div>
          <p className="text-xs font-medium text-gray-400 uppercase tracking-wider">Total Records Matched</p>
          <h3 className="text-2xl font-bold text-gray-900 dark:text-white mt-1">{totalRecords}</h3>
        </div>
      </div>

      {/* System Administrator Metrics */}
      <div className="bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl p-5 flex items-center space-x-4 shadow-sm hover:shadow-md transition-shadow">
        <div className="p-3 rounded-lg bg-indigo-50 dark:bg-indigo-900/20 text-indigo-600 dark:text-indigo-400">
          <ShieldCheck size={24} />
        </div>
        <div>
          <p className="text-xs font-medium text-gray-400 uppercase tracking-wider">Active Filter Lane</p>
          <h3 className="text-lg font-bold text-indigo-600 dark:text-indigo-400 capitalize mt-1.5">{activeFilter}</h3>
        </div>
      </div>

      {/* Operational Personnel Allocation Metric */}
      <div className="bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl p-5 flex items-center space-x-4 shadow-sm hover:shadow-md transition-shadow">
        <div className="p-3 rounded-lg bg-amber-50 dark:bg-amber-900/20 text-amber-600 dark:text-amber-400">
          <HardHat size={24} />
        </div>
        <div>
          <p className="text-xs font-medium text-gray-400 uppercase tracking-wider">Worker Registry Health</p>
          <span className="inline-flex items-center text-xs font-medium px-2 py-0.5 rounded mt-2 bg-emerald-50 text-emerald-700 dark:bg-emerald-900/20 dark:text-emerald-400">
            Operational
          </span>
        </div>
      </div>

      {/* Core Consumer Metric */}
      <div className="bg-white dark:bg-slate-900 border border-gray-200 dark:border-slate-800 rounded-xl p-5 flex items-center space-x-4 shadow-sm hover:shadow-md transition-shadow">
        <div className="p-3 rounded-lg bg-emerald-50 dark:bg-emerald-900/20 text-emerald-600 dark:text-emerald-400">
          <UserCheck size={24} />
        </div>
        <div>
          <p className="text-xs font-medium text-gray-400 uppercase tracking-wider">Gateway Authorization</p>
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">ABAC Strategy Enforced</p>
        </div>
      </div>

    </div>
  );
};

export default UsersTelemetryHero;