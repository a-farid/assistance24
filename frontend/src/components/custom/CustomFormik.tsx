"use client";
import { Formik, Form, Field, ErrorMessage } from "formik";
import FormError from "@/components/custom/FormError";
import Button from "@mui/material/Button";
import Loading from "@/components/custom/Loading";
import { z } from "zod";
import { IField } from "@/utils/interface/FormikField";
import { ReactNode } from "react";
import { validateForm } from "@/utils/validators";

type Props = {
  initialValues: any;
  formSchema: any;
  onSubmit: any;
  fields: any;
  isLoading: boolean;
  children?: ReactNode;
};

const CustomFormik = ({ initialValues, formSchema, onSubmit, fields, isLoading, children }: Props) => {
  type FormValues = z.infer<typeof formSchema>;

  return (
    <Formik<FormValues>
      initialValues={initialValues}
      validate={(values) => validateForm(values, formSchema)}
      onSubmit={onSubmit}
      validateOnMount
    >
      {(formik) => {
        return (
          <>
            {children}
            <Form>
              {fields.data.map((field: IField, index: number) => (
                // 💡 Architectural Fix: Maintain simple grid row structure without clipping hazards
                <div key={index} className="w-full grid grid-cols-3 my-5 items-start">

                  {/* Column 1: Semantic Labels */}
                  <label htmlFor={field.name} className="col-span-1 font-bold p-2 text-gray-700">
                    {field.label}
                  </label>

                  {/* Column 2 & 3: Input Controls & Inline Validation Errors */}
                  <div className="col-span-2 flex flex-col relative w-full">
                    {(() => {
                      switch (field.type) {
                        case "select":
                          return (
                            <Field
                              className="font-bold p-2 border w-full rounded"
                              autoComplete={field.autocomplete || "off"}
                              as="select"
                              id={field.name}
                              name={field.name}
                            >
                              <option value="" className="text-center">
                                ---------- Select -----------
                              </option>
                              {field.options &&
                                field.options.map((op, idx) => (
                                  <option key={idx} value={op.value}>
                                    {op.label}
                                  </option>
                                ))}
                            </Field>
                          );
                        case "radio":
                          return (
                            <div className="flex items-center justify-start gap-4 p-2">
                              {field.options &&
                                field.options.map((op, idx) => (
                                  <label key={idx} className="flex items-center gap-1 cursor-pointer">
                                    <Field type="radio" id={`${field.name}_${idx}`} name={field.name} value={op.value} />
                                    <span>{op.label}</span>
                                  </label>
                                ))}
                            </div>
                          );
                        case "file":
                          return (
                            <input
                              className="font-bold p-2 border w-full rounded"
                              type="file"
                              id={field.name}
                              name={field.name}
                              onChange={(event: any) => {
                                formik.setFieldValue(field.name, event.currentTarget.files[0]);
                              }}
                            />
                          );
                        case "number":
                        case "tel":
                        case "checkbox":
                        case "date":
                        case "time":
                        case "text":
                          return (
                            <Field
                              className="font-bold p-2 border w-full rounded"
                              autoComplete={field.autocomplete || "off"}
                              as="input"
                              type={field.type}
                              id={field.name}
                              name={field.name}
                            />
                          );
                        case "password":
                        case "check_db":
                        case "custom":
                          return field.render ? field.render(formik, field.name) : null;
                        default:
                          return <h1 className="text-red-500 font-bold">Invalid Field Configuration</h1>;
                      }
                    })()}

                    {/* 💡 Architectural Fix: Error message container positioned safely directly under the input field */}
                    <div className="w-full min-h-[20px] mt-1 text-left">
                      <ErrorMessage name={field.name} component={FormError} />
                    </div>
                  </div>

                </div>
              ))}

              <div className="w-full flex items-center justify-center mt-6">
                {isLoading ? (
                  <Loading />
                ) : (
                  <Button
                    variant="contained"
                    type="submit"
                    className="bg-slate-600 hover:bg-slate-700 w-full text-white py-2"
                    disabled={!formik.isValid || formik.isSubmitting}
                  >
                    {fields.submitBtn || "Submit"}
                  </Button>
                )}
              </div>
            </Form>
          </>
        );
      }}
    </Formik>
  );
};

export default CustomFormik;