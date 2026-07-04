"use client";

import React from "react";
import { useRouter } from "next/navigation";
import { toast } from "react-hot-toast";
import { useLogoutMutation } from "@/lib/api/authApi"; // Standardized naming targeting TanStack
import log from "@/utils/logger";
import { KeyRound, LogOut, UserCog } from "lucide-react";
import UserImage from "./UserPhoto";
import { useAuthAuthorization } from "@/lib/store/authStore";

type ProfileProps = {
  setOpenProfileBar: (value: boolean) => void;
};

function Profile({ setOpenProfileBar }: ProfileProps) {
  const router = useRouter();
  const { user } = useAuthAuthorization()
  
  // 💡 1. Initialize our decoupled TanStack logout execution tunnel
  const { mutate: logout, isPending } = useLogoutMutation();

  // 💡 2. Clean Streamlined Event Handler
   const handleLogout = () => {
    log.info("ProfileBar", "Initiating session termination sequence...");
    toast.success("Start logout")
    

    
    logout(undefined, {
      onSuccess: (responseData: any) => {
        const message = responseData?.message || "Logged out successfully.";
        console.log('responseData-logout', responseData);
        toast.success(message);
        setOpenProfileBar(false);
        router.push("/login"); 
      },
      onError: (error: any) => {
        log.error("ProfileBar", "Logout network request exception:", error);
        router.push("/login");
      }
    });
  };

  return (
    <>
      <div className="absolute right-10 top-10 w-[280px] border p-2 bg-gradient-global text-black dark:bg-slate-900 dark:text-white rounded-md shadow-lg">
        <div className="flex items-center justify-center flex-col w-full">
          <div className="flex items-center justify-center w-full py-5">
            <UserImage widthHeight={40} />
            <div>
              <h1 className="w-full text-start font-bold text-[20px]"> {user.username} </h1>
            </div>
          </div>
          <div className="w-full px-5">
            <div className="flex items-center justify-center flex-col text-[5px]">
              <button
                className="w-full h-6 p-3 flex py-5 items-center justify-between gap-2 hover:bg-gray-50 dark:hover:bg-slate-700 hover:scale-105 hover:opacity-90 cursor-pointer"
                onClick={() => {
                  router.push("/profile");
                  setOpenProfileBar(false);
                }}
              >
                <UserCog />
                <span className="font-bold text-[15px] w-full">
                  mon Profile
                </span>
              </button>
              <button
                className="w-full h-6 p-3 flex py-5 items-center justify-between gap-2 hover:bg-gray-50 dark:hover:bg-slate-700 hover:scale-105 hover:opacity-90 cursor-pointer"
                onClick={() => router.push("/profile/change-password")}
              >
                <KeyRound />
                <span className="font-bold text-[15px] w-full">
                  Changer mot de passe
                </span>
              </button>
              <button
                className="w-full h-6 p-3 flex py-5 items-center justify-between gap-2 hover:bg-gray-50 dark:hover:bg-slate-700 hover:scale-105 hover:opacity-90 cursor-pointer"
                onClick={handleLogout}
                disabled={isPending}
              >
                <LogOut />
                <span className="font-bold text-[15px] w-full">
                  Logout
                </span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

export default Profile;
