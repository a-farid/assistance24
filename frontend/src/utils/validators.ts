import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import { z, ZodError } from "zod";

// 🎨 Utility: Dynamic Class Tailoring
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

// ⚙️ Core Adapter: Formik-to-Zod Error Parser
export const validateForm = (values: any, schema: z.ZodTypeAny) => {
  try {
    schema.parse(values);
  } catch (error) {
    if (error instanceof ZodError) {
      return error.formErrors.fieldErrors;
    }
  }
};

/* =========================================================================
   🌍 DYNAMIC LOCALIZED VALIDATION ARCHETYPE
   ========================================================================= */

// 💡 Password Complexity Validation Factory
export const getPasswordValidation = (t: (key: string) => string) =>
  z.string()
    .min(6, { message: t("password.min") })
    .regex(/[A-Z]/, { message: t("password.uppercase") })
    .regex(/[0-9]/, { message: t("password.numeric") })
    .regex(/[!@#$%^&*()_?><]/, { message: t("password.special") });

// 💡 Generic Text Content Validation Factory
export const getTextValidation = (t: (key: string) => string) =>
  z.string()
    .min(3, { message: t("text.min") })
    .regex(/^[a-zA-Z0-9\s]+$/, { message: t("text.alphanumeric") });

// 💡 Secure Corporate Email Validation Factory
export const getEmailValidation = (t: (key: string) => string) =>
  z.string()
    .email({ message: t("email.invalid") });

// 💡 E.164 Global Standard Telephony Validation Factory
export const getPhoneValidation = (t: (key: string) => string) =>
  z.string()
    .regex(/^\+?[1-9]\d{1,14}$/, { message: t("phone.invalid") });

// 💡 System Reference Metric Validation Factory
export const getNumberValidation = (t: (key: string) => string) =>
  z.number()
    .min(0, { message: t("number.positive") });

// 💡 Security MFA/OTP Passcode Validation Factory
export const getCodeValidation = (t: (key: string) => string) =>
  z.string()
    .length(4, { message: t("code.length") });

// 💡 Boolean / Terms Verification Factory (Crucial for compliance gates)
export const getCheckboxValidation = (t: (key: string) => string) =>
  z.boolean()
    .refine((val) => val === true, { message: t("checkbox.required") });

// 💡 System UUID / Database Primary Key Validation (For clean dynamic route filtering)
export const getUuidValidation = (t: (key: string) => string) =>
  z.string()
    .uuid({ message: t("uuid.invalid") });

// 💡 Date / Booking Constraint Validation (Ensures past timestamps are rejected)
export const getFutureDateValidation = (t: (key: string) => string) =>
  z.string()
    .datetime({ message: t("date.invalid") })
    .refine((dateStr) => new Date(dateStr) > new Date(), {
      message: t("date.future"),
    });