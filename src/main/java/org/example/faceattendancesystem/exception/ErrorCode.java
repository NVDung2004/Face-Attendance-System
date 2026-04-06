package org.example.faceattendancesystem.exception;


import lombok.Getter;
import org.springframework.http.HttpStatus;
import org.springframework.http.HttpStatusCode;

@Getter
public enum ErrorCode {
    EMAIL_EXISTED(1001, "Email already exists", HttpStatus.BAD_REQUEST),
    FILE_EMPTY(1002, "File is empty", HttpStatus.BAD_REQUEST),
    FILE_TOO_LARGE(1003, "File too large", HttpStatus.PAYLOAD_TOO_LARGE),
    INVALID_FILE_TYPE(1004, "Invalid file type", HttpStatus.BAD_REQUEST),
    FILE_UPLOAD_FAILED(1005, "File upload failed", HttpStatus.INTERNAL_SERVER_ERROR),
    DELETE_FILE_FAILED(1006, "Delete file failed", HttpStatus.INTERNAL_SERVER_ERROR),
    CATEGORY_ALREADY_EXISTS(1007, "Category already exists", HttpStatus.BAD_REQUEST),
    CATEGORY_NOT_FOUND(1008, "Category not found", HttpStatus.NOT_FOUND),
    LIST_EMPTY(1009, "List is empty", HttpStatus.BAD_REQUEST),
    SUB_CATEGORY_NOT_FOUND(1010, "Sub category not found", HttpStatus.BAD_REQUEST),
    SUB_CATEGORY_NOT_EXISTS(1011, "Sub category not found", HttpStatus.BAD_REQUEST),
    SUB_CATEGORY_ALREADY_EXISTS(1012, "Sub category already exists", HttpStatus.BAD_REQUEST),
    CATEGORY_NOT_EXISTS(1013, "Category not found", HttpStatus.BAD_REQUEST),
    PRODUCT_ALREADY_EXISTS(1014, "Product already exists", HttpStatus.BAD_REQUEST),
    PRODUCT_NOT_EXISTS(1015, "Product not found", HttpStatus.BAD_REQUEST),
    PRODUCT_IMG_NOT_EXISTS(1016, "Product image not found", HttpStatus.BAD_REQUEST),
    PRODUCT_DETAIL_NOT_EXISTS(1017, "Product detail not found", HttpStatus.BAD_REQUEST),
    PRODUCT_DETAIL_ALREADY_EXISTS(1018, "Product detail already exists", HttpStatus.BAD_REQUEST),
    INVALID_KEY(8888, "Invalid key", HttpStatus.BAD_REQUEST),
    UNCATEGORIZED_EXCEPTION(9999, "Uncategorized exception", HttpStatus.SERVICE_UNAVAILABLE),
    USER_NOT_EXISTED(1019, "User not found", HttpStatus.NOT_FOUND),
    UNAUTHORIZED(1020, "You do not have permission", HttpStatus.FORBIDDEN),
    UNAUTHENTICATED(1021, "Unauthenticated", HttpStatus.UNAUTHORIZED),
    USER_EXISTED(1022, "User already exists", HttpStatus.BAD_REQUEST),
    EMAIL_ALREADY_EXISTED(1023, "Email already exists", HttpStatus.BAD_REQUEST),
    VERIFICATION_CODE_INVALID(1053, "Verification code invalid", HttpStatus.BAD_REQUEST),
    ORDER_NOT_FOUND(2001, "Order not found", HttpStatus.NOT_FOUND),
    ORDER_INVALID_STATUS(2002, "Invalid order status", HttpStatus.BAD_REQUEST),
    ORDER_ALREADY_CANCELLED(2003, "Order has already been cancelled", HttpStatus.BAD_REQUEST),
    ORDER_CANNOT_BE_UPDATED(2004, "Order cannot be updated", HttpStatus.BAD_REQUEST),
    ORDER_PAYMENT_FAILED(2005, "Payment failed", HttpStatus.INTERNAL_SERVER_ERROR),
    ORDER_ALREADY_PAID(2006, "Order has already been paid", HttpStatus.BAD_REQUEST),
    ORDER_ACCESS_DENIED(2007, "You are not allowed to access this order", HttpStatus.FORBIDDEN),
    ORDER_CREATE_FAILED(2008, "Failed to create order", HttpStatus.INTERNAL_SERVER_ERROR),
    ORDER_CANNOT_REPAY(2009, "Only orders with failed payment can be repaid", HttpStatus.BAD_REQUEST),
    ORDER_DETAIL_NOT_FOUND(2010, "Order detail not found", HttpStatus.NOT_FOUND),
    ORDER_DETAIL_ALREADY_EXISTS(2011, "Order detail already exists for this order and product", HttpStatus.BAD_REQUEST),
    ORDER_DETAIL_INVALID_QUANTITY(2012, "Invalid quantity for order detail", HttpStatus.BAD_REQUEST),
    ORDER_DETAIL_UPDATE_FAILED(2013, "Failed to update order detail", HttpStatus.INTERNAL_SERVER_ERROR),
    ORDER_DETAIL_DELETE_FAILED(2014, "Failed to delete order detail", HttpStatus.INTERNAL_SERVER_ERROR),
    ORDER_DETAIL_PRODUCT_NOT_FOUND(2015, "Product not found for order detail", HttpStatus.NOT_FOUND),
    ORDER_DETAIL_ORDER_NOT_FOUND(2016, "Order not found for order detail", HttpStatus.NOT_FOUND),
    PAYMENT_INVALID_CHECKSUM(3001, "Invalid checksum from payment gateway", HttpStatus.BAD_REQUEST),
    PAYMENT_AMOUNT_MISMATCH(3002, "Amount does not match order", HttpStatus.BAD_REQUEST),
    PAYMENT_TRANSACTION_FAILED(3003, "Payment transaction failed", HttpStatus.INTERNAL_SERVER_ERROR),
    PAYMENT_DUPLICATE_CALLBACK(3004, "Payment has already been processed", HttpStatus.BAD_REQUEST),
    PAYMENT_ORDER_NOT_FOUND(3005, "Order not found for payment", HttpStatus.NOT_FOUND),
    PAYMENT_METHOD_NOT_SUPPORTED(3006, "Payment method not supported", HttpStatus.BAD_REQUEST),
    PAYMENT_NOT_SUCCESSFUL(3007, "Payment was not successful", HttpStatus.BAD_REQUEST),
    PAYMENT_LOG_FAILED(3008, "Failed to log payment transaction", HttpStatus.INTERNAL_SERVER_ERROR),
    INVALID_INPUT(4001, "Invalid input", HttpStatus.BAD_REQUEST),
    WRONG_PASSWORD(1009, "Current password is incorrect", HttpStatus.BAD_REQUEST),
    NOTIFICATION_NOT_FOUND(1011, "Notification not found", HttpStatus.NOT_FOUND),
    INSUFFICIENT_STOCK(1012, "Insufficient stock", HttpStatus.BAD_REQUEST),
    REFRESH_TOKEN_NOT_FOUND(1101, "Refresh token not found", HttpStatus.NOT_FOUND),
    REFRESH_TOKEN_EXPIRED(1102, "Refresh token expired", HttpStatus.UNAUTHORIZED),
    REFRESH_TOKEN_REVOKED(1103, "Refresh token has been revoked", HttpStatus.UNAUTHORIZED),
    REFRESH_TOKEN_INVALID(1104, "Refresh token is invalid", HttpStatus.UNAUTHORIZED),
    SAME_PASSWORD(1010, "New password must be different from current password", HttpStatus.BAD_REQUEST),
    LEAVE_REQUEST_NOT_FOUND(1201, "Leave request not found", HttpStatus.NOT_FOUND),
    LEAVE_REQUEST_ALREADY_PROCESSED(1202, "Leave request has already been processed", HttpStatus.BAD_REQUEST),
    LEAVE_REQUEST_CONFLICT(1203, "You already have a leave request for this date", HttpStatus.CONFLICT),
    LEAVE_REQUEST_PAST_DATE(1204, "Cannot request leave for past date", HttpStatus.BAD_REQUEST),
    LEAVE_REQUEST_INVALID_TYPE(1205, "Invalid leave type", HttpStatus.BAD_REQUEST),
    BAD_REQUEST(4000, "Bad request", HttpStatus.BAD_REQUEST),
    // Lỗi nghiệp vụ OT
    OT_REQUEST_CONFLICT(4002, "An OT request already exists for this date", HttpStatus.CONFLICT),
    OT_REQUEST_NOT_FOUND(4003, "Overtime request not found", HttpStatus.NOT_FOUND),
    INVALID_ACTION(400, "Invalid action for current resource status",HttpStatus.NOT_FOUND),
    // Lỗi người dùng (Chúng ta dùng USER_NOT_EXISTED, nhưng tôi sẽ thêm một mã rõ ràng hơn)
    USER_NOT_FOUND_OT_CONTEXT(4004, "User not found for OT request context", HttpStatus.NOT_FOUND),

    // Lỗi Khóa OT (OT Lock)
    OT_LOCK_ACTIVE(4005, "Check-out is blocked: You must check out after the approved OT end time.", HttpStatus.FORBIDDEN),
    NOT_FOUND(4001, "Resource not found", HttpStatus.NOT_FOUND),
    INVALID_FACE_VECTOR(1301, "Invalid face vector", HttpStatus.BAD_REQUEST),
    FACE_VECTOR_NOT_FOUND(1300, "Face vector not found", HttpStatus.NOT_FOUND),
    
    //  Password Security
    WEAK_PASSWORD(1105, "Password does not meet security requirements", HttpStatus.BAD_REQUEST),
    FACE_NOT_MATCHED(1302, "Face recognition failed", HttpStatus.UNAUTHORIZED);




    ErrorCode(int code, String message, HttpStatusCode statusCode) {
        this.code = code;
        this.message = message;
        this.statusCode = statusCode;
    }

    private int code;
    private String message;
    private HttpStatusCode statusCode;
}