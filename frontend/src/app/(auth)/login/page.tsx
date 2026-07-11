type Props = {};
import Button from "@mui/material/Button";
import Link from "next/link";
import LoginForm from "./_LoginForm";
import { getTranslations } from "next-intl/server";
import { Metadata } from "next";


export const metadata: Metadata = {
  title: "Login",
  description: "Login to access your account",
};

async function LoginPage({}: Props) {
  const t = await getTranslations("LoginPage");
  return (
    <div className="border-2 p-5 max-w-md mx-auto mt-52">
      <div>
        <h2>{t("title")}</h2>
      </div>
      <div>
        <div className="flex items-center flex-col w-full">
          <LoginForm />
          <hr />
        </div>
      </div>
      <div className="flex items-center justify-center w-full">
        <p className="text-center">{t('forgetPw')}</p>
        <Link href={"/forgot_password"}>
          <Button className="w-full text-center ml-2" variant="text">
            Cliquer ici
          </Button>
        </Link>
      </div>
    </div>
  );
}

export default LoginPage;
