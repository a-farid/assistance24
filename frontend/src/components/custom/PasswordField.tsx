"use client";
import { Field, FormikProps } from "formik";
import { useState } from "react";
import { AiOutlineEye, AiOutlineEyeInvisible } from "react-icons/ai";

export const Passwordfield = (formik: FormikProps<any>, fieldName: string) => {
  const [showPassword, setShowPassword] = useState(false);
  console.log('formik errors', formik.errors);
  return (
    <>
      <>
        <Field
          autoComplete="off"
          className="col-span-2 font-bold p-2 border w-full"
          type={showPassword ? "text" : "password"}
          id={fieldName}
          name={fieldName}
          />
          <div className="mx-2 absolute right-0 top-[20px] transform -translate-y-1/2" onClick={() => setShowPassword(!showPassword)}>
            {showPassword ? <AiOutlineEyeInvisible /> : <AiOutlineEye />}
          </div>
      </>
      <>
        <div></div>
        <div className="col-span-2 grid">
        </div>
      </>
    </>
  );
};
