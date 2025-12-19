from marshmallow import Schema, fields, validate, ValidationError


class DataEntrySchema(Schema):
    """Schema for data entry validation"""
    name = fields.Str(required=True, validate=validate.Length(min=1, max=255))
    email = fields.Email(required=True)
    phone = fields.Str(allow_none=True, validate=validate.Length(max=50))
    address = fields.Str(allow_none=True)


class ValidateRequestSchema(Schema):
    """Schema for validation request"""
    name = fields.Str(required=True, validate=validate.Length(min=1, max=255))
    email = fields.Email(required=True)
    phone = fields.Str(allow_none=True, validate=validate.Length(max=50))
    address = fields.Str(allow_none=True)
    check_fuzzy = fields.Bool(load_default=True)


class AddDataRequestSchema(Schema):
    """Schema for add data request"""
    name = fields.Str(required=True, validate=validate.Length(min=1, max=255))
    email = fields.Email(required=True)
    phone = fields.Str(allow_none=True, validate=validate.Length(max=50))
    address = fields.Str(allow_none=True)


class ValidationResponseSchema(Schema):
    """Schema for validation response"""
    valid = fields.Bool()
    is_duplicate = fields.Bool()
    duplicate_type = fields.Str(allow_none=True)
    similarity_score = fields.Float()
    matched_entry = fields.Dict(allow_none=True)
    content_hash = fields.Str()
    action_taken = fields.Str(allow_none=True)
    entry_id = fields.Int(allow_none=True)


class AddDataResponseSchema(Schema):
    """Schema for add data response"""
    success = fields.Bool()
    message = fields.Str()
    entry_id = fields.Int(allow_none=True)
    entry = fields.Dict(allow_none=True)
    validation_result = fields.Dict(allow_none=True)


class ErrorResponseSchema(Schema):
    """Schema for error response"""
    error = fields.Str()
    message = fields.Str()
    details = fields.Dict(allow_none=True)


class HealthResponseSchema(Schema):
    """Schema for health check response"""
    status = fields.Str()
    timestamp = fields.DateTime()
    database = fields.Str()
    version = fields.Str()


class StatsResponseSchema(Schema):
    """Schema for statistics response"""
    total_entries = fields.Int()
    total_attempts = fields.Int()
    duplicates_rejected = fields.Int()
    entries_accepted = fields.Int()
    rejection_rate = fields.Float()