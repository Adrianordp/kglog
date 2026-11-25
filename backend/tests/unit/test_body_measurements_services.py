from dataclasses import replace
from unittest.mock import AsyncMock

import pytest

from app.core.exceptions import (
    BodyMeasurementsNotFoundException,
    CannotChangeIdException,
    CannotSetIdException,
    UserNotFoundException,
)
from app.entities.body_measurements import BodyMeasurements
from app.entities.user import User
from app.services.body_measurements_services import BodyMeasurementsServices


@pytest.mark.asyncio
async def test_create_body_measurements(
    body_measurements: BodyMeasurements,
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    expected = replace(body_measurements, id=1)
    body_measurements_repository.create_body_measurement.return_value = expected

    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    result = await service.create_body_measurement(body_measurements)

    assert result == expected


@pytest.mark.asyncio
async def test_create_body_measurements_user_not_found(
    body_measurements: BodyMeasurements,
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    user_repository.get_user_by_id.return_value = None

    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    with pytest.raises(UserNotFoundException):
        await service.create_body_measurement(body_measurements)


@pytest.mark.asyncio
async def test_create_body_measurements_cannot_set_id(
    body_measurements: BodyMeasurements,
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    body_measurements_with_id = replace(body_measurements, id=1)

    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    with pytest.raises(CannotSetIdException):
        await service.create_body_measurement(body_measurements_with_id)


@pytest.mark.asyncio
async def test_delete_body_measurement(
    body_measurements: BodyMeasurements,
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    bm_in = replace(body_measurements, id=1)
    if bm_in.id is None:
        pytest.fail("Body measurement ID should not be None")
    body_measurements_repository.get_body_measurement_by_id.return_value = bm_in
    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    await service.delete_body_measurement(bm_in.id)

    body_measurements_repository.delete_body_measurement.assert_called_once_with(
        bm_in.id
    )


@pytest.mark.asyncio
async def test_delete_body_measurement_not_found(
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    body_measurements_repository.get_body_measurement_by_id.return_value = None

    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    with pytest.raises(BodyMeasurementsNotFoundException):
        await service.delete_body_measurement(1)


@pytest.mark.asyncio
async def test_get_body_measurement_by_id(
    body_measurements: BodyMeasurements,
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    bm_in = replace(body_measurements, id=1)
    if bm_in.id is None:
        pytest.fail("Body measurement ID should not be None")
    body_measurements_repository.get_body_measurement_by_id.return_value = bm_in
    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    result = await service.get_body_measurement_by_id(bm_in.id)

    assert result == bm_in


@pytest.mark.asyncio
async def test_get_body_measurement_by_user_id(
    user: User,
    body_measurements: BodyMeasurements,
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    bm_in = replace(body_measurements, id=1)
    user_repository.get_user_by_id.return_value = replace(
        user, id=bm_in.id_user
    )
    if bm_in.id_user is None:
        pytest.fail("User ID should not be None")
    body_measurements_repository.get_body_measurement_by_user_id.return_value = [
        bm_in
    ]

    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    result = await service.get_body_measurement_by_user_id(bm_in.id_user)

    assert result == [bm_in]


@pytest.mark.asyncio
async def test_get_body_measurement_by_user_id_not_found(
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    user_repository.get_user_by_id.return_value = None
    body_measurements_repository.get_body_measurement_by_user_id.return_value = []

    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    with pytest.raises(UserNotFoundException):
        await service.get_body_measurement_by_user_id(1)


@pytest.mark.asyncio
async def test_get_body_measurements(
    body_measurements: BodyMeasurements,
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    bm_in = replace(body_measurements, id=1)
    body_measurements_repository.get_body_measurements.return_value = [bm_in]

    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    result = await service.get_body_measurements()

    assert result == [bm_in]


@pytest.mark.asyncio
async def test_update_body_measurement(
    body_measurements: BodyMeasurements,
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    bm_in = replace(body_measurements, id=1)
    if bm_in.id is None:
        pytest.fail("Body measurement ID should not be None")
    body_measurements_repository.get_body_measurement_by_id.return_value = bm_in

    bm_update = replace(body_measurements, height=180.0)

    body_measurements_repository.update_body_measurement.return_value = (
        bm_update
    )

    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    result = await service.update_body_measurement(bm_in.id, bm_update)

    assert result == bm_update


@pytest.mark.asyncio
async def test_update_body_measurement_not_found(
    body_measurements: BodyMeasurements,
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    bm_in = replace(body_measurements, id=1)
    if bm_in.id is None:
        pytest.fail("Body measurement ID should not be None")
    body_measurements_repository.get_body_measurement_by_id.return_value = None

    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    bm_update = replace(body_measurements, height=180.0)

    with pytest.raises(BodyMeasurementsNotFoundException):
        await service.update_body_measurement(bm_in.id, bm_update)


@pytest.mark.asyncio
async def test_update_body_measurement_cannot_change_id(
    body_measurements: BodyMeasurements,
    user_repository: AsyncMock,
    body_measurements_repository: AsyncMock,
):
    bm_in = replace(body_measurements, id=1)
    if bm_in.id is None:
        pytest.fail("Body measurement ID should not be None")
    body_measurements_repository.get_body_measurement_by_id.return_value = bm_in
    service = BodyMeasurementsServices(
        body_measurements_repository=body_measurements_repository,
        user_repository=user_repository,
    )

    bm_update = replace(body_measurements, id=999)

    with pytest.raises(CannotChangeIdException):
        await service.update_body_measurement(bm_in.id, bm_update)
