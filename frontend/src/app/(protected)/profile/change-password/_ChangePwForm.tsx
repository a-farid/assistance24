"use client";

import { z } from "zod";
import { useRouter } from "next/navigation";
import toast from "react-hot-toast";
import CustomFormik from "@/components/custom/CustomFormik";
import React from "react";
import { useTranslations } from 'next-intl';
import { useChangePwMutation } from "@/lib/api/authApi";
import log from "@/utils/logger";
import { I_ApiResponseOne } from "@/utils/interface/standard_interface";
import { FormField } from "@/utils/interface/FormikField";

const formSchema = z
  .object({
    old_password: z.string().min(3, { message: "Minimum of 6 characters" }),
    new_password: z.string().min(6, { message: "Minimum of 6 characters" }),
    new_password_confirm: z.string().min(6, { message: "Minimum of 6 characters" }),
  })
  .refine((data) => data.new_password === data.new_password_confirm, {
    message: "Passwords do not match",
    path: ["new_password_confirm"],
  });

type FormValues = z.infer<typeof formSchema>;

const initialValues: FormValues = {
  old_password: "",
  new_password: "",
  new_password_confirm: "",
};

type Props = {};

function ChangePwForm({}: Props) {
  const router = useRouter();
  const t = useTranslations('ChangePwPage');

  const ChangePwFields = new FormField(t('changePwBtn'), [
  { label: t('old_password'), name: "old_password", type: "password" },
  { label: t('new_password'), name: "new_password", type: "password" },
  { label: t('new_password_confirm'), name: "new_password_confirm", type: "password" },
  ]);
  const { mutate: changePassword, isPending } = useChangePwMutation();

  const onSubmit = (values: FormValues) => {
    changePassword(values, {
      onSuccess: (responseData: I_ApiResponseOne<undefined>) => {
        const message = responseData.message || "Password updated successful."
        log.info("changePassword", message);
        toast.success(message);
        router.push("/"); // Secure client routing transition
      },
      onError: (error: any) => {
        const serverMessage = error?.response?.data?.message || "changePassword rejected. Verify credentials.";
        toast.error(serverMessage);
        log.error("changePassword", "changePassword process failure context:", error);
        router.refresh()
      }
    });
  };

  return (
    <div className="max-w-[600px] mx-auto">
      <CustomFormik
        initialValues={initialValues}
        formSchema={formSchema}
        onSubmit={onSubmit}
        fields={ChangePwFields}
        isLoading={isPending}
      />
    </div>
  );
}

export default ChangePwForm;