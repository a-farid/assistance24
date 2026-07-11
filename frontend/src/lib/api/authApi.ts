"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api/axiosClient";
import { useAuthStore } from "@/lib/store/authStore";
import log from "@/utils/logger";
import { I_ApiResponseOne } from "@/utils/interface/standard_interface";
import { IUser } from "@/utils/interface/user_interfaces";

interface LoginCredentials {
  username: string;
  password: string;
}
interface ChangePwredentials {
  old_password: string;
  new_password: string;
}

export function useLoginMutation() {
  const {setUser} = useAuthStore();
  const queryClient = useQueryClient();

  return useMutation<I_ApiResponseOne<IUser>, Error, LoginCredentials>({
    mutationFn: async (credentials: LoginCredentials) => {
      const response = await api.post("/auth/login", credentials);
      return response.data;
    },
    onSuccess: (data: I_ApiResponseOne<IUser>) => {
      if (data?.success && data?.item) {
        // Direct atomic update to persistent Zustand memory
        setUser(data.item);
        // Clear old caches from prior logged-in user profiles
        queryClient.clear();
      }
    },
  });
}

export function useChangePwMutation() {
  return useMutation<I_ApiResponseOne<undefined>, Error, ChangePwredentials>({
    mutationFn: async (credentials: ChangePwredentials) => {
      const response = await api.put("/auth/change_password", credentials);
      return response.data;
    }
  });
}

export function useLogoutMutation() {
  const clearAuth = useAuthStore((state) => state.clearAuth);
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async () => {

      const response = await api.post("/auth/logout");
      return response.data;
    },
    onSuccess: (data: any) => {
      if (data?.success) {
        // Direct atomic update to persistent Zustand memory
        log.info("AuthMutation", "Executing optimistic local session teardown...");

        clearAuth();
        // Clear old caches from prior logged-in user profiles
        queryClient.clear();
      }
    },
  });
}