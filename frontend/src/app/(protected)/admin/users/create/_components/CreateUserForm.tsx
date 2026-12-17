"use client";
import CustomFormik from "@/components/custom/CustomFormik";
import { z } from "zod";
import { useRouter } from "next/navigation";
import toast from "react-hot-toast";
import Loading from "@/components/custom/Loading";
import { useLocale, useTranslations } from "next-intl";
import { FormField } from "@/utils/interface/FormikField";
import { CreateUserFields_en, CreateUserFields_de } from "./CreateUserFields";
import { useCreateUser } from "@/lib/api/usersApi";
import { I_ApiResponseOne } from "@/utils/interface/standard_interface";
import { IUser } from "@/utils/interface/user_interfaces";
import log from "@/utils/logger";
import { getEmailValidation, getPhoneValidation, getTextValidation } from "@/utils/validators";


function CreateUserForm() {
  const t = useTranslations("CreateUserPage");
  const tErrors = useTranslations('errors');

  const locale = useLocale();
  const router = useRouter();

  const formSchema = z.object({
  first_name: getTextValidation(tErrors),
  last_name: getTextValidation(tErrors),
  adress: getTextValidation(tErrors),
  phone: getPhoneValidation(tErrors),
  email: getEmailValidation(tErrors),
  username: getTextValidation(tErrors),
  role: z.enum(["client", "worker"], { required_error: "Role is required" }),
});
type FormValues = z.infer<typeof formSchema>;
const initialValues: FormValues = {
  first_name: "",
  last_name: "",
  adress: "",
  phone: "",
  email: "",
  username: "",
  role: "client",
};
  const CreateUserFields = locale === "de" ? CreateUserFields_de : CreateUserFields_en;
  const formField = new FormField(CreateUserFields.submitBtn, CreateUserFields.data);

  const { mutate: createUser, isPending } = useCreateUser();

  const onSubmit = async (values: FormValues) => {
    console.log('useCreateUser', values);
    createUser(values, {
      onSuccess: (responseData: I_ApiResponseOne<IUser>) => {
        log.info("LoginForm", t("userCreatedSuccessfully"));
        toast.success(t("userCreatedSuccessfully"));
        router.push("/admin/users"); // Secure client routing transition
      },
      onError: (error: any) => {
        const serverMessage = t("createUserError") || "Authentication rejected. Verify credentials.";
        toast.error(serverMessage);
        log.error("LoginForm", serverMessage, error);
      }
    });


  };

  return (
    <div className="max-w-[600px] mx-auto">
      {isPending ? ( <Loading /> ) :
        (<CustomFormik
          initialValues={initialValues}
          formSchema={formSchema}
          onSubmit={onSubmit}
          fields={formField}
          isLoading={isPending}
        /> )}
    </div>
  );
}

export default CreateUserForm;
