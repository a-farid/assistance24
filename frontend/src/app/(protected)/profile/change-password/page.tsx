import React from "react";
import ChangePwForm from "./_ChangePwForm";
import { useTranslations } from "next-intl";

type Props = {};

const page = (_props: Props) => {
    const t = useTranslations('ChangePwPage');
  
  return (
    <div>
      <h2>{t('title')}</h2>
      <ChangePwForm />
    </div>
  );
};

export default page;
